"""Local-only model; prompt contains only a precomputed claim catalog."""
import json
from pathlib import Path
from urllib.parse import urlparse
from urllib.request import ProxyHandler, Request, build_opener


def ask(catalog, version='v2', backend='llama', endpoint='http://127.0.0.1:18913', model='qwen2.5:0.5b'):
    parsed = urlparse(endpoint)
    if parsed.scheme != 'http' or parsed.hostname not in ('127.0.0.1', 'localhost', '::1') or parsed.username or parsed.password:
        raise ValueError('Only local model endpoints allowed')
    prompt = (Path(__file__).parent / 'prompts' / f'{version}.txt').read_text(encoding='utf-8')
    data = [{k: c[k] for k in ('id', 'options')} for c in catalog] if version in ('v3', 'v4') else catalog
    prompt += ('\nINPUT:\n' if version in ('v3', 'v4') else '\nКАТАЛОГ:\n') + json.dumps(data, ensure_ascii=False)
    if backend == 'ollama':
        path = '/api/generate'
        payload = {'model': model, 'prompt': prompt, 'stream': False,
                   'format': 'json', 'options': {'temperature': 0, 'seed': 42, 'num_predict': 1800, 'num_ctx': 8192}}
    elif backend == 'llama':
        path = '/v1/chat/completions'
        payload = {'messages': [{'role': 'user', 'content': prompt}], 'temperature': 0,
                   'seed': 42, 'max_tokens': 1800, 'response_format': {'type': 'json_object'}}
    else:
        raise ValueError('Unknown backend')
    request = Request(endpoint.rstrip('/') + path, data=json.dumps(payload).encode(),
                      headers={'Content-Type': 'application/json'})
    with build_opener(ProxyHandler({})).open(request, timeout=240) as response:
        data = json.load(response)
    return data['response'] if backend == 'ollama' else data['choices'][0]['message']['content']


def audit(raw, catalog):
    """Allowlist gate rejects unverified paraphrases; human classifies their meaning."""
    known = {c['id']: c for c in catalog}
    rows, accepted, seen = [], [], set()
    try:
        obj = json.loads(raw)
        if not isinstance(obj, dict) or set(obj) != {'claims'} or not isinstance(obj['claims'], list):
            raise ValueError('schema')
        entries = obj['claims']
    except (ValueError, TypeError):
        return [{'claim': raw, 'actual': 'JSON claims required', 'result': 'fail',
                 'error_type': 'structural', 'correction': 'deterministic fallback'}], False
    for entry in entries:
        if not isinstance(entry, dict):
            rows.append({'claim': str(entry), 'actual': 'id/text object required', 'result': 'fail',
                         'error_type': 'structural', 'correction': 'deterministic fallback'})
            continue
        key, text = entry.get('id'), entry.get('text')
        c = known.get(key) if isinstance(key, str) else None
        valid = c is not None and text in c['options'] and key not in seen and set(entry) == {'id', 'text'}
        rows.append({'claim': text, 'actual': c['options'][0] if c else 'нет данных',
                     'source': c['source'] if c else None, 'result': 'pass' if valid else 'review',
                     'error_type': None if valid else 'unverified_requires_human_classification',
                     'correction': None if valid else (c['options'][0] if c else 'remove unknown claim')})
        seen.add(key if isinstance(key, str) else '<invalid>')
        accepted.append(valid)
    missing = set(known) - seen
    for key in sorted(missing):
        rows.append({'claim': f'missing {key}', 'actual': known[key]['options'][0],
                     'source': known[key]['source'], 'result': 'fail', 'error_type': 'omission',
                     'correction': known[key]['options'][0]})
    return rows, bool(entries) and all(accepted) and not missing
