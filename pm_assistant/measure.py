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
    for r in rows:
        groups.setdefault(str(r['trial']), {})[r['phase']] = float(r['seconds'])
    if any(not math.isfinite(v) or v < 0 for g in groups.values() for v in g.values()):
        raise ValueError('Durations must be finite and nonnegative')
    complete = [g for g in groups.values() if all(k in g for k in ('manual', 'generation', 'review', 'correction'))]
    if len(complete) < 3:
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
    p.add_argument('--phase', choices=['manual', 'generation', 'review', 'correction', 'development'], required=True)
    p.add_argument('--trial', type=int, required=True)
    p.add_argument('--csv', type=Path, default=Path('pm-measurements.csv'))
    p.add_argument('--operator', required=True)
    a = p.parse_args()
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
