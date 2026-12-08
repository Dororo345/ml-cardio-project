"""python -m pm_assistant.cli --help"""
import argparse
from datetime import datetime, timedelta, timezone
import hashlib
import json
from pathlib import Path
import time
from .facts import build, claims
from .github import GitHub, collect
from .model import ask, audit


def save(path, data):
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')


def run(snapshot, start, end, output, scope=None, backend='none', endpoint='http://127.0.0.1:18913', version='v4'):
    began = time.perf_counter()
    output = Path(output)
    output.mkdir(parents=True, exist_ok=True)
    facts = build(snapshot, start, end, scope)
    catalog = claims(facts)
    for name, data in [('snapshot', snapshot), ('facts', facts), ('catalog', catalog)]:
        save(output / f'{name}.json', data)
    status, raw, rows, valid = 'disabled', '', [], False
    model_start = time.perf_counter()
    if backend != 'none':
        try:
            if version == 'v4':
                entries = []
                for index, claim in enumerate(catalog):
                    response = ask([claim], version, backend, endpoint)
                    (output / f'model-call-{index:02d}.txt').write_text(response, encoding='utf-8')
                    obj = json.loads(response)
                    if not isinstance(obj, dict) or set(obj) != {'claims'} or not isinstance(obj['claims'], list):
                        raw = response
                        raise ValueError('Invalid per-claim model schema')
                    entries.extend(obj['claims'])
                raw = json.dumps({'claims': entries}, ensure_ascii=False)
            else:
                raw = ask(catalog, version, backend, endpoint)
            rows, valid = audit(raw, catalog)
            status = 'validated' if valid else 'rejected'
        except (OSError, ValueError, KeyError, TypeError):
            status = 'unavailable'
    model_seconds = time.perf_counter() - model_start
    (output / 'model-response.txt').write_text(raw, encoding='utf-8')
    save(output / 'audit.json', rows)
    texts = [x['text'] for x in json.loads(raw)['claims']] if valid else [c['options'][0] for c in catalog]
    lines = ['# КардиоПрогноз — статус проекта', '', f'Период UTC: [{start}, {end}).',
             'Тип: черновик. Утверждение человеком: не выполнено.', '', '## Проверенные показатели', '']
    lines += [f'- {text}' for text in texts]
    lines += ['', '## Задачи на конец периода', '', '| Issue | Состояние | FLOW в работе | Признак блокировки |', '|---|---|---|---|']
    for n, s in facts['issue_states'].items():
        lines.append(f'| [#{n}](https://github.com/{facts["repository"]}/issues/{n}) | {s["state"]} | {s["in_progress"]} | {s["blocked"]} |')
    lines += ['', '## Границы и источники', ''] + ['- ' + s for s in facts['limitations']]
    lines += ['- ' + u for u in facts['sources']] + ['- ' + w for w in facts['warnings']]
    lines += ['', '## Раскрытие использования ИИ', '',
              f'Инструмент: Qwen2.5-0.5B-Instruct через {backend}; промпт {version}; статус {status}.',
              'Назначение: формулирование текста по рассчитанному Python каталогу.',
              'При отказе или отклонении ответа опубликован шаблон Python, а не текст ИИ.',
              'Автоматическая проверка: точное соответствие разрешённым формулировкам.',
              'Проверка и утверждение человеком: не выполнены; ответственный — назначаемый командой PM.']
    (output / 'report.md').write_text('\n'.join(lines) + '\n', encoding='utf-8')
    metadata = {'backend': backend, 'model': 'Qwen2.5-0.5B-Instruct', 'prompt_version': version,
                'status': status, 'human_review': None, 'model_seconds': model_seconds,
                'generation_and_gate_seconds': time.perf_counter() - began,
                'snapshot_sha256': hashlib.sha256((output / 'snapshot.json').read_bytes()).hexdigest(),
                'prompt_sha256': hashlib.sha256((Path(__file__).parent / 'prompts' / f'{version}.txt').read_bytes()).hexdigest(),
                'parameters': {'temperature': 0, 'seed': 42, 'max_tokens': 1800},
                'generated_at': datetime.now(timezone.utc).isoformat()}
    save(output / 'metadata.json', metadata)
    return metadata


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--repo', default='Dororo345/ml-cardio-project')
    parser.add_argument('--snapshot', type=Path)
    parser.add_argument('--start')
    parser.add_argument('--end')
    parser.add_argument('--scope', help='Comma-separated issue numbers; default whole repository')
    parser.add_argument('--output', default='pm-output')
    parser.add_argument('--backend', choices=['none', 'llama', 'ollama'], default='none')
    parser.add_argument('--endpoint', default='http://127.0.0.1:18913')
    parser.add_argument('--prompt', choices=['v1', 'v2', 'v3', 'v4'], default='v4')
    args = parser.parse_args()
    began = time.perf_counter()
    snapshot = json.loads(args.snapshot.read_text(encoding='utf-8')) if args.snapshot else collect(GitHub(args.repo))
    collected = time.perf_counter() - began
    end = args.end or snapshot['collected_at']
    start = args.start or (datetime.fromisoformat(end.replace('Z', '+00:00')) - timedelta(days=7)).isoformat()
    scope = [int(n) for n in args.scope.split(',')] if args.scope else None
    meta = run(snapshot, start, end, args.output, scope, args.backend, args.endpoint, args.prompt)
    meta['collection_seconds'] = collected
    save(Path(args.output) / 'metadata.json', meta)
    print(json.dumps(meta, ensure_ascii=False))


if __name__ == '__main__':
    main()
