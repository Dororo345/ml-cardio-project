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
| Встроенный справочный ИИ-помощник (ЛЗ 12) | Отчёт ЛЗ12 сохранён отдельно в материалах курса | 26/40 на учебном наборе; в main не обнаружен подтверждённый коммит этой реализации |
| PM-ассистент (ЛЗ13) | [PR #51](https://github.com/Dororo345/ml-cardio-project/pull/51) | Реальные отчёты из GitHub в ветке PR, не main |
| WSJF / статус / сценарии (ЛЗ14) | [PR #52](https://github.com/Dororo345/ml-cardio-project/pull/52) | Приоритизация и панель в ветке PR, не main |

| Презентация 15 минут (текстовая карта) | [Слайды и тайминг](DEFENSE_SLIDES_OUTLINE.md) | Сам PowerPoint доступен отдельно; фактическое выступление не заявлено |
| Резюме и профессиональный профиль | [Резюме и LinkedIn-черновик](RESUME_PROFILE.md) | Требуется заполнить личные данные перед публикацией |
| Итоговый реестр ЛЗ1–15 | [Реестр](ARTIFACT_REGISTER.md) | Найденное и пробелы без догадок |
| План и факт | [Таблица](PLAN_VS_FACT.md) | Н/Д там, где нет проверяемого исходного плана |
| Извлечённые уроки | [Lessons Learned](LESSONS_LEARNED.md) | Документальная ретроспектива по evidence |
| Демонстрация и интервью | [Гайд](DEMO_AND_INTERVIEW.md) | Воспроизводимый сценарий и вопросы |

## Открытые контрольные точки на дату среза

- [Issue #46](https://github.com/Dororo345/ml-cardio-project/issues/46): требуется независимая UAT-приёмка.
- [Issue #50](https://github.com/Dororo345/ml-cardio-project/issues/50): требуется устранить несоответствие показа 13 полей SYN-001.
- [Issue #40](https://github.com/Dororo345/ml-cardio-project/issues/40): административные критерии ветки/релиза.
- [PR #45](https://github.com/Dororo345/ml-cardio-project/pull/45), [#51](https://github.com/Dororo345/ml-cardio-project/pull/51), [#52](https://github.com/Dororo345/ml-cardio-project/pull/52): открыты и не слиты в main.
- Финансовая модель ЛЗ3 и подтверждённый фактический бюджет в доступной выборке не найдены; гипотетический сценарий ЛЗ14 не считать фактическими ROI/NPV.

## Правила точности

- Показатели привязаны к дате и окружению; historical DORA не являются текущим SLA.
- Synthetic-медицинские данные допустимы для демонстрации, настоящие пациентские данные не вводить.
- Это портфолио собрано по имеющимся репозиторным и учебным материалам, не является записью состоявшегося очного выступления или независимой экспертизы.
- При оформлении учебной сдачи раскрытие использования ИИ согласуется с правилами курса (методичка, раздел 1.4).
