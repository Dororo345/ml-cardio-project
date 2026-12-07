# ЛЗ 15 — итоговое портфолио проекта «КардиоПрогноз»

**Дата среза:** 07.12.2026. **Репозиторий:** https://github.com/Dororo345/ml-cardio-project. **Статус:** учебный прототип; не медицинский инструмент и не готовый клинический релиз.

> **Маршрут просмотра за 5 минут.** 1) прочитать ограничения и описание MVP в [корневом README](https://github.com/Dororo345/ml-cardio-project/blob/main/README.md); 2) открыть [версию V3](https://github.com/Dororo345/ml-cardio-project/tree/main/CardioPrognoz_V3), поддерживающую вход, 13 признаков, ML/SHAP, mock и CSV; 3) посмотреть [выполнение CI и DORA](https://github.com/Dororo345/ml-cardio-project/blob/main/docs/ops/LZ10_CHECKLIST.md); 4) ознакомиться с [планом vs фактом](PLAN_VS_FACT.md), [уроками](LESSONS_LEARNED.md) и [сценарием показа](DEMO_AND_INTERVIEW.md); 5) увидеть нерешённые вопросы и незавершённые PR.

## Навигация по результатам

| Тема | Артефакт | Что подтверждено |
|---|---|---|
| MVP/исследовательская ML-модель | [README](https://github.com/Dororo345/ml-cardio-project/blob/main/README.md), [метрики](https://github.com/Dororo345/ml-cardio-project/blob/main/data/metrics.json) | Исторические train/test метрики, не клиническая оценка |
| Пять пользовательских функций версии V3 | [V3](https://github.com/Dororo345/ml-cardio-project/tree/main/CardioPrognoz_V3), [PR #38](https://github.com/Dororo345/ml-cardio-project/pull/38) | Функциональность с учебными данными |
| GitHub Flow и две технические итерации | [ЛЗ 9](https://github.com/Dororo345/ml-cardio-project/tree/main/docs/lz9) | Верифицируемые события, моделируемые части указаны отдельно |
| CI / staging / DORA | [ЛЗ 10](https://github.com/Dororo345/ml-cardio-project/blob/main/docs/ops/LZ10_CHECKLIST.md), [DORA](https://github.com/Dororo345/ml-cardio-project/blob/main/docs/ops/LZ10_DORA.md) | CI main, исторические значения staging; не production |
| QA / UAT / runbook | [PR #45](https://github.com/Dororo345/ml-cardio-project/pull/45), [Issue #46](https://github.com/Dororo345/ml-cardio-project/issues/46) | Технические проверки, независимый UAT пока не выполнен |
| Встроенный справочный ИИ-помощник (ЛЗ 12) | [Обзор с метриками](LZ12_AI_FUNCTION_EVIDENCE.md); оригинал отчёта отдельно | 26/40 на учебном наборе; в main не обнаружен подтверждённый коммит этой реализации |
| PM-ассистент (ЛЗ13) | [PR #51](https://github.com/Dororo345/ml-cardio-project/pull/51) | Реальные отчёты из GitHub в ветке PR, не main |
| WSJF / статус / сценарии (ЛЗ14) | [PR #52](https://github.com/Dororo345/ml-cardio-project/pull/52) | Приоритизация и панель в ветке PR, не main |
| Презентация 15 минут | [PowerPoint](assets/LZ15_CardioPrognoz_Defense.pptx), [тайминг](DEFENSE_SLIDES_OUTLINE.md) | Файл находится в ветке; фактическое выступление не заявлено |
| Резюме и профессиональный профиль | [Word](assets/LZ15_CardioPrognoz_Resume_RU.docx), [LinkedIn-черновик](RESUME_PROFILE.md) | Указаны прямые ссылки; личные контакты не придуманы, профиль не опубликован |
| Исходники ЛЗ2–7 | [Аудит оригиналов](SOURCE_AUDIT_LZ2_TO_LZ7.md) | Оригиналы получены из чата; полный состав в скачиваемом комплекте |
| Плановая финансовая модель ЛЗ3 | [ROI / NPV](FINANCIAL_BASELINE.md) | TCO 2,5 млн ₸, ROI 36%, NPV 392 тыс. ₸; это план, не факт |
| Итоговый реестр ЛЗ1–15 | [Реестр](ARTIFACT_REGISTER.md) | Найденное и пробелы без догадок |
| План и факт | [Таблица](PLAN_VS_FACT.md) | Плановые часы, бюджет, резерв и Monte Carlo восстановлены из ЛЗ3–7; actual Н/Д там, где нет измерений |
| Извлечённые уроки | [Lessons Learned](LESSONS_LEARNED.md) | Документальная ретроспектива по evidence |
| Демонстрация и интервью | [Гайд](DEMO_AND_INTERVIEW.md) | Воспроизводимый сценарий и вопросы |


## Файлы, размещённые внутри этой ветки GitHub

Автоматически сформированные **из Markdown-источников данного PR**, проверенные задачей [LZ15 Export](https://github.com/Dororo345/ml-cardio-project/actions/runs/47844234706):

- [PowerPoint — 15 слайдов](assets/LZ15_CardioPrognoz_Defense.pptx)
- [Word — итоговый отчёт](assets/LZ15_CardioPrognoz_Report_RU.docx)
- [Excel — план/факт, формулы, реестр](assets/LZ15_CardioPrognoz_Plan_Fact.xlsx) (сохранённые кэши: E6 = −1, E7 = −3)
- [Word — резюме](assets/LZ15_CardioPrognoz_Resume_RU.docx)
- [Word — сценарий демонстрации и ответы на собеседовании](assets/LZ15_CardioPrognoz_Interview_RU.docx)

Файлы теперь находятся **в ветке PR #53**; до одобрения и merge их нельзя называть частью `main`. Скрипт воспроизведения: [build_assets.py](scripts/build_assets.py).

## Дополнительные проверки

- [Подтверждённые результаты ИИ-функции ЛЗ12](LZ12_AI_FUNCTION_EVIDENCE.md) — обзор исходного отчёта; сам оригинал и архив демонстрации всё ещё вне main
- [Репетиция, альтернативный показ, независимая приёмка](REHEARSAL_AND_HANDOFF.md) — чек-лист, без ложных отметок о проведении
- [Резюме с прямыми ссылками](RESUME_PROFILE.md) — версия для профессионального профиля; LinkedIn не редактировался

## Открытые контрольные точки на дату среза

- [Issue #46](https://github.com/Dororo345/ml-cardio-project/issues/46): требуется независимая UAT-приёмка.
- [Issue #50](https://github.com/Dororo345/ml-cardio-project/issues/50): требуется устранить несоответствие показа 13 полей SYN-001.
- [Issue #40](https://github.com/Dororo345/ml-cardio-project/issues/40): административные критерии ветки/релиза.
- [PR #45](https://github.com/Dororo345/ml-cardio-project/pull/45), [#51](https://github.com/Dororo345/ml-cardio-project/pull/51), [#52](https://github.com/Dororo345/ml-cardio-project/pull/52): открыты и не слиты в main.
- Плановая финансовая модель ЛЗ3 **получена** и разобрана: [TCO/ROI/NPV](FINANCIAL_BASELINE.md). **Фактический бюджет и экономия не подтверждены**; сценарий ЛЗ14 не смешивать с ЛЗ3.

## Правила точности

- Показатели привязаны к дате и окружению; historical DORA не являются текущим SLA.
- Synthetic-медицинские данные допустимы для демонстрации, настоящие пациентские данные не вводить.
- Это портфолио собрано по имеющимся репозиторным и учебным материалам, не является записью состоявшегося очного выступления или независимой экспертизы.
- При оформлении учебной сдачи раскрытие использования ИИ согласуется с правилами курса (методичка, раздел 1.4).

## Источники из приложенных файлов (07.12.2026)

Оригинальные ЛЗ2–7 (DOCX и XLSX) получены, проверены и включены в отдельный скачиваемый пакет, который не является частью репозитория GitHub. В этой ветке доступен [проверяемый текстовый аудит источников](SOURCE_AUDIT_LZ2_TO_LZ7.md). Оригиналы ЛЗ1 и ЛЗ8 пока не предоставлены.
