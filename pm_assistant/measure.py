"""Time a human task: python -m pm_assistant.measure --phase manual --trial 1."""
import argparse
import csv
from datetime import datetime, timezone
import json
import math
from pathlib import Path
import time


def economy(rows, development_seconds=None):
    groups = {}
    development_rows = []
    for r in rows:
        phase = r['phase']
        if phase not in ('manual', 'generation', 'review', 'correction', 'development'):
            raise ValueError('Unknown measurement phase: ' + phase)
        # Empty cells are missing observations, never zero-duration work.
        if r.get('seconds') in (None, ''):
            continue
        seconds = float(r['seconds'])
        if not math.isfinite(seconds) or seconds < 0:
            raise ValueError('Durations must be finite and nonnegative')
        if phase == 'development':
            development_rows.append(seconds)
            continue
        group = groups.setdefault(str(r['trial']), {})
        if phase in group:
            raise ValueError('Duplicate phase for trial ' + str(r['trial']))
        group[phase] = seconds
    if development_rows:
        if development_seconds is not None:
            raise ValueError('Specify development in CSV or argument, not both')
        development_seconds = sum(development_rows)
    if development_seconds is not None:
        development_seconds = float(development_seconds)
        if not math.isfinite(development_seconds) or development_seconds < 0:
            raise ValueError('Development duration must be finite and nonnegative')
    complete = [g for g in groups.values() if all(k in g for k in ('manual', 'generation', 'review', 'correction'))]
    if len(complete) < 3 or len(complete) != len(groups):
        return {'saving_seconds': None, 'payback_reports': None,
                'reason': 'Требуются минимум три сопоставимых полных ручных и автоматических замера.'}
    savings = [g['manual'] - g['generation'] - g['review'] - g['correction'] for g in complete]
    saving = sum(savings) / len(savings)
    return {'saving_seconds': saving, 'trials': len(complete), 'development_seconds': development_seconds,
            'payback_reports': math.ceil(development_seconds / saving) if development_seconds is not None and saving > 0 else None,
            'reason': 'Нет окупаемости при неположительной экономии.' if saving <= 0 else
                      'Не измерена разработка.' if development_seconds is None else None}


def main():
    p = argparse.ArgumentParser(description=__doc__)
    mode = p.add_mutually_exclusive_group(required=True)
    mode.add_argument('--phase', choices=['manual', 'generation', 'review', 'correction', 'development'])
    mode.add_argument('--calculate', type=Path, help='Calculate from an actual measurement CSV')
    p.add_argument('--trial', type=int)
    p.add_argument('--csv', type=Path, default=Path('pm-measurements.csv'))
    p.add_argument('--operator')
    p.add_argument('--development-hours', type=float, help='Measured development labor, if not recorded in CSV')
    p.add_argument('--result', type=Path, help='Save calculated result as JSON')
    a = p.parse_args()
    if a.calculate:
        try:
            with a.calculate.open(newline='', encoding='utf-8-sig') as stream:
                result = economy(list(csv.DictReader(stream)),
                                 None if a.development_hours is None else a.development_hours * 3600)
        except (OSError, KeyError, TypeError, ValueError) as exc:
            p.error(str(exc))
        text = json.dumps(result, ensure_ascii=False, indent=2) + '\n'
        if a.result:
            a.result.write_text(text, encoding='utf-8')
        print(text, end='')
        return
    if a.trial is None or not a.operator:
        p.error('--phase requires --trial and --operator')
    if a.result or a.development_hours is not None:
        p.error('--result and --development-hours require --calculate')
    input('Подготовьте материалы. Enter — начать таймер: ')
    stamp, began = datetime.now(timezone.utc).isoformat(), time.perf_counter()
    input('Выполните работу. Enter — завершить: ')
    row = {'trial': a.trial, 'phase': a.phase, 'seconds': round(time.perf_counter()-began, 3),
           'started_at': stamp, 'operator': a.operator}
    exists = a.csv.exists()
    with a.csv.open('a', newline='', encoding='utf-8') as f:
        w = csv.DictWriter(f, fieldnames=list(row))
        if not exists:
            w.writeheader()
        w.writerow(row)
    print(json.dumps(row, ensure_ascii=False))


if __name__ == '__main__':
    main()
