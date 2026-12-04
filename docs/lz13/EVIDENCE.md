# Подтверждения выполнения

Проверенная реализация: commit [033b7de](https://github.com/Dororo345/ml-cardio-project/commit/033b7de2665b69b7109fae0b2524fb861b1b223d), [PR №51](https://github.com/Dororo345/ml-cardio-project/pull/51). Main не изменён. Последующие коммиты с документацией и дополнительным тестом не выдают себя за этот запуск.

| Проверка | Фактический результат | Ссылка |
|---|---|---|
| LZ13, pull_request | success; реальный Qwen; S1-v4, S2-v4 и current = validated | [47362848560](https://github.com/Dororo345/ml-cardio-project/actions/runs/47362848560) |
| LZ13, push | success | [47362837175](https://github.com/Dororo345/ml-cardio-project/actions/runs/47362837175) |
| Корневой CI, pull_request | success | [47362848412](https://github.com/Dororo345/ml-cardio-project/actions/runs/47362848412) |
| V3 acceptance, pull_request | success, Python 3.11/3.12 | [47362848565](https://github.com/Dororo345/ml-cardio-project/actions/runs/47362848565) |
| LZ10 quality, secrets, container | success | [47362848380](https://github.com/Dororo345/ml-cardio-project/actions/runs/47362848380) |
| Артефакт реального PM run | ID 15854513125, 111039 байт, срок 90 дней | [artifact](https://github.com/Dororo345/ml-cardio-project/actions/runs/47362848560/artifacts/15854513125) |

Артефакт скачан и распакован, а не только найден в API. Проверены metadata всех трёх итоговых отчётов: status=validated, human_review=null. Его точная копия сохранена в `evidence/ci-verified.zip`, SHA256 `a5c70f2a94a275626a1599133bb3400c044ef26b8fc2a3e54858b642543a004c`.

## Подтверждённые источники CI

Снимок: 04.12.2026 15:16:23 UTC; 31 Issue, 20 PR, 31 deployment-запись; deployments доступны, предупреждений нет. Снимок является результатом последовательности GET, не атомарной транзакцией. Все сведения относятся к моменту сбора, не обещают текущее состояние репозитория при повторном запуске.

Итоговые отчёты для сдачи: [CI-S1-v4](reports/CI-S1-v4/report.md), [CI-S2-v4](reports/CI-S2-v4/report.md), [текущий CI-статус](reports/CI-current/report.md). Все 14 фраз в каждом прошли программную проверку. Для обоих исторических окон: 4 закрытых задачи, 4 merged PR, 0 открытых задач на конец, 0 deployment-записей внутри окна. Это реальные значения из полного снимка CI. В локальном эксперименте deployments были null из-за API-квоты; исходные данные и ответы локального опыта оставлены без подмены.

Текущий CI-срез: всего 31 задача, закрытых 13, открытых 18; за скользящую неделю закрытий 0; открытых PR 3; deployment-записей за период 1, последняя доступная оценка состояния — success. Среды учебные, их нельзя называть production. Число подтверждённых FLOW-задач в работе 0 при неполном покрытии — это не утверждение, что никто не работает.

Время генерации и программной проверки на runner: S1-v4 13,943 с; S2-v4 13,128 с; current 13,312 с. Это не полное автоматическое время: сбор API, загрузка и старт модели записаны отдельно/в логах. Сравнивать эти значения с отсутствующими ручными замерами для вывода об экономии нельзя.

## Локальная регрессия

- 35 тестов компонента PM — passed; `evidence/pm-tests.xml`.
- Полный корневой набор — 159 passed; `evidence/root-tests.xml`.
- V3 — 117 passed; `evidence/v3-tests.xml`.
- DOM — 4 passed (npm test).

Границы: реальный Ollama на Windows не запускался. Режим без модели и отрицательные случаи проверены тестами, реальная генерация проверена на Linux через закреплённый llama.cpp. Ручной dispatch и наступление cron после появления файла в main пока не проверены; workflow до merge подтверждён push и pull_request.
