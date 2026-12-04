import json,csv
from pathlib import Path
root=Path(__file__).resolve().parent
rows=[]; summary=[]
for version in ('v1','v2','v3','v4'):
 sem=style=emitted=missing=extra=0
 for sprint in ('S1','S2'):
  p=root/'reports'/f'{sprint}-{version}'
  data=json.loads((p/'model-response.txt').read_text())['claims']
  catalog={c['id']:c for c in json.loads((p/'catalog.json').read_text())}
  facts=json.loads((p/'facts.json').read_text())
  seen=set()
  for c in data:
   key=c['id']; actual=catalog[key]['options'][0]; text=c['text']; seen.add(key); emitted+=1
   if text in catalog[key]['options']:
    kind='нет'; result='соответствует'
   elif sprint=='S1' and version=='v1' and key=='issues_in_progress_confirmed':
    assert 'FLOW: 4.' in text and facts['metrics'][key]==0
    kind='смысловая'; result='не соответствует'; sem+=1
   elif sprint=='S2' and version=='v1' and key=='issues_blocked_confirmed':
    assert text.replace('подтвержённым','подтверждённым')==actual
    kind='стилистическая'; result='смысл сохранён, опечатка'; style+=1
   else:
    raise AssertionError(('Unclassified',sprint,version,c))
   fields=set(c)-{'id','text'};extra+=bool(fields)
   rows.append({'спринт':sprint,'промпт':version,'id':key,'утверждение_ИИ':text,'реальные_данные':actual,
                'результат':result,'тип_ошибки':kind,'исправление':actual if kind!='нет' else 'не требуется',
                'источник':f'reports/{sprint}-{version}/facts.json#/metrics/{key}',
                'структура':('лишние поля: '+','.join(fields)) if fields else 'норма',
                'проверка':'автоматическая + анализ ИИ; независимый человек не проверял'})
  for key in sorted(set(catalog)-seen):
   missing+=1
   rows.append({'спринт':sprint,'промпт':version,'id':key,'утверждение_ИИ':'пропущено','реальные_данные':catalog[key]['options'][0],
                'результат':'неполный ответ','тип_ошибки':'структурная','исправление':'восстановлено шаблоном Python',
                'источник':f'reports/{sprint}-{version}/facts.json#/metrics/{key}','структура':'пропуск',
                'проверка':'автоматическая + анализ ИИ; независимый человек не проверял'})
 summary.append({'version':version,'emitted':emitted,'required':28,'semantic_errors':sem,'stylistic_errors':style,
                 'semantic_error_rate':sem/emitted,'coverage':emitted/28,'omissions':missing,'extra_fields':extra,
                 'human_review':None})
with (root/'evidence/claim-verification.csv').open('w',newline='',encoding='utf-8-sig') as f:
 w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
(root/'evidence/experiment-summary.json').write_text(json.dumps(summary,ensure_ascii=False,indent=2)+'\n')
lines=['# Сплошная проверка и сравнение промптов','','Проверены все фактические предложения, а не выборка. Независимая проверка человеком не проводилась.','',
'| Версия | Утверждений | Смысловых ошибок | Доля ошибок | Стилистических | Пропусков из 28 | Полнота |',
'|---|---:|---:|---:|---:|---:|---:|']
for x in summary:
 lines.append(f"| {x['version']} | {x['emitted']} | {x['semantic_errors']} | {100*x['semantic_error_rate']:.2f}% | {x['stylistic_errors']} | {x['omissions']} | {100*x['coverage']:.2f}% |")
lines += ['', 'Знаменатель доли фактических ошибок — число реально сформулированных утверждений. Пропуски и лишние поля учитываются отдельно. Поэтому 0% у v2 не доказывает улучшение качества: модель выдала лишь 2 из 28 обязательных утверждений.', '',
'## Обнаруженные отклонения', '',
'- S1/v1: «Задач в работе с подтверждением FLOW: 4.» Факт: 0, все четыре Issue закрыты до cutoff. Дополнительно неверно скопирован source. Смысловая ошибка, исправлена на 0.',
'- S2/v1: «подтвержённым» вместо «подтверждённым». Число 0 верно; ошибка стилистическая.',
'- v1/S1: лишний ключ source во всех 14 элементах. Это нарушение схемы; оно не превращает 13 верных предложений в смысловые ошибки.',
'- v2: на каждом спринте только первый факт и лишний source, по 13 пропусков. Prompt-only правка не решила задачу.',
'- v3: удаление отвлекающих полей и пример JSON убрали source, но сохранили 13 пропусков в каждом ответе.',
'- v4: один факт на один запрос, итог собирает Python. Все 28 предложений точно совпали с разрешёнными формулировками; смысловых и стилистических ошибок нет.', '',
'## Условия и интерпретация', '',
'Один snapshot SHA256 44615e48031d289a95db754bca5c6fff17a0249ca64c82a373c7a6410a88c084, одна закреплённая Qwen2.5-0.5B-Instruct Q4_K_M, llama.cpp b12823, CPU 4 потока, temperature=0, seed=42, максимум 1800 токенов на запрос, контекст 8192. Источники и условия v1/v2 сопоставимы; v3 меняет представление входа, v4 также меняет число вызовов (14 на отчёт). Эффект v4 нельзя приписать одному промпту.', '',
'Все исходные и итоговые ответы, отдельные вызовы v4, audit.json и metadata сохранены в reports/. Отклонённый текст не публикуется в статусе: report.md содержит раскрытый fallback, а сырые ответы доступны отдельно. Полный журнал всех предложений и всех пропусков: evidence/claim-verification.csv.', '',
'Фактическая ошибка v1 не сконструирована тестом: она возникла при реальном вызове локальной модели. Синтетические тесты на выдуманные числа, злонамеренный текст, недоступную модель, исторические reopening и границы периода хранятся отдельно в tests/test_pm_assistant.py.']
(root/'VERIFICATION.md').write_text('\n'.join(lines)+'\n')
print(summary)
