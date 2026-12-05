"""Recompute committed report evidence without network access or an AI model.

This checks internal consistency, not authenticity of an external source.
Run from any directory: python /path/to/docs/lz13/verify_saved.py
"""
import hashlib
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))

from pm_assistant.facts import build, claims
from pm_assistant.model import audit


def verify(directory):
    def read(name):
        return json.loads((directory / f'{name}.json').read_text(encoding='utf-8'))

    snapshot, facts, catalog, metadata = [read(n) for n in ('snapshot', 'facts', 'catalog', 'metadata')]
    checks = {
        'facts': build(snapshot, facts['start'], facts['end_exclusive'], facts['scope']) == facts,
        'catalog': claims(facts) == catalog,
        'snapshot_sha256': hashlib.sha256((directory / 'snapshot.json').read_bytes()).hexdigest()
        == metadata['snapshot_sha256'],
        'prompt_sha256': hashlib.sha256((ROOT / 'pm_assistant' / 'prompts' /
                                         (metadata['prompt_version'] + '.txt')).read_bytes()).hexdigest()
        == metadata['prompt_sha256'],
    }
    rows, valid = audit((directory / 'model-response.txt').read_text(encoding='utf-8'), catalog)
    checks['model_status'] = metadata['status'] in ('validated', 'rejected') and valid == (
        metadata['status'] == 'validated')
    checks['audit'] = rows == read('audit')
    if not all(checks.values()):
        raise ValueError(f'{directory.name}: inconsistent evidence: {checks}')
    return {'report': directory.name, 'model_status': metadata['status'], 'checks': checks}


if __name__ == '__main__':
    results = [verify(p) for p in sorted((ROOT / 'docs' / 'lz13' / 'reports').iterdir()) if p.is_dir()]
    if not results:
        raise ValueError('No saved reports found')
    print(json.dumps({'verified_report_sets': len(results), 'results': results}, ensure_ascii=False, indent=2))
