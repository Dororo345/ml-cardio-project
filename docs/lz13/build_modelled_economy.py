"""Reproduce a labelled hypothetical example; never overwrite real evidence."""
import csv
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from pm_assistant.measure import economy


def build():
    directory = Path(__file__).parent / 'evidence' / 'modelled'
    with (directory / 'measurements.csv').open(newline='', encoding='utf-8') as stream:
        rows = list(csv.DictReader(stream))
    if not rows or any(r.get('data_kind') != 'synthetic_assumption' for r in rows):
        raise ValueError('This example accepts labelled synthetic assumptions only')
    result = economy(rows)
    savings = []
    for trial in ('1', '2', '3'):
        phases = {r['phase']: float(r['seconds']) for r in rows if r['trial'] == trial}
        saving = phases['manual'] - sum(phases[k] for k in ('generation', 'review', 'correction'))
        savings.append({'trial': trial, 'saving_seconds': saving, 'saving_minutes': saving / 60})
    output = {
        'data_kind': 'synthetic_assumption',
        'notice': 'Учебный модельный сценарий; не реальные замеры студента и не доказанный эффект проекта.',
        'assumption_author': 'ChatGPT/Codex, по запросу пользователя',
        'process_role': 'student preparing a PM status report (hypothetical)',
        'automated_seconds_breakdown_assumed': {'collection': 10, 'runtime_start': 35, 'generation_and_gate': 15},
        'cold_download_included': False,
        'condition': 'Model weights and engine are already cached; no first-time download.',
        'trials': savings,
        'result': result,
        'saving_minutes': result['saving_seconds'] / 60,
        'weekly_reports_assumed': 1,
        'payback_weeks_assumed': result['payback_reports'],
        'semester_weeks_assumed': 16,
        'net_seconds_after_assumed_semester': 16 * result['saving_seconds'] - result['development_seconds'],
        'human_measurements_performed': False,
    }
    (directory / 'economy.json').write_text(json.dumps(output, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
    print(json.dumps(output, ensure_ascii=False, indent=2))


if __name__ == '__main__':
    build()
