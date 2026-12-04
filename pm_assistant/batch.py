"""Reproduce historical comparison and current report, one snapshot and one model."""
import argparse
from datetime import timedelta
import json
from pathlib import Path
import time
from .cli import run, save
from .facts import dt
from .github import GitHub, collect
from .runtime import server, ENGINE_SHA, MODEL_SHA

SPRINTS = [
    ('S1', '2026-11-07T13:17:47Z', '2026-11-07T13:27:35Z', [14, 15, 16, 17]),
    ('S2', '2026-11-07T13:29:17Z', '2026-11-07T13:40:09Z', [18, 19, 20, 21]),
]


def main():
    p = argparse.ArgumentParser()
    p.add_argument('--repo', default='Dororo345/ml-cardio-project')
    p.add_argument('--snapshot', type=Path)
    p.add_argument('--output', type=Path, default=Path('pm-output'))
    p.add_argument('--cache', default='/tmp/cardio-pm-model')
    p.add_argument('--no-model', action='store_true')
    a = p.parse_args()
    a.output.mkdir(parents=True, exist_ok=True)
    began = time.perf_counter()
    snapshot = json.loads(a.snapshot.read_text(encoding='utf-8')) if a.snapshot else collect(GitHub(a.repo))
    seconds = time.perf_counter() - began
    save(a.output/'snapshot.json', snapshot)
    save(a.output/'collection.json', {'seconds': seconds, 'replay': bool(a.snapshot), 'api_requests': snapshot.get('api_requests')})
    def execute(backend, endpoint='http://127.0.0.1:18913'):
        for name, start, end, scope in SPRINTS:
            for version in ('v1', 'v2', 'v3', 'v4'):
                meta = run(snapshot, start, end, a.output/f'{name}-{version}', scope, backend, endpoint, version)
                print(name, version, meta['status'], flush=True)
        end = snapshot['collected_at']
        start = (dt(end)-timedelta(days=7)).isoformat()
        meta = run(snapshot, start, end, a.output/'current', backend=backend, endpoint=endpoint)
        print('current', meta['status'], flush=True)
    if a.no_model:
        execute('none')
    else:
        with server(a.cache, a.output/'runtime') as endpoint:
            execute('llama', endpoint)
    save(a.output/'runtime-pins.json', {'engine_sha256': ENGINE_SHA, 'model_sha256': MODEL_SHA})


if __name__ == '__main__':
    main()
