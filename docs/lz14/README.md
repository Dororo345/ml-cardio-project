# ЛЗ14 КардиоПрогноз — в GitHub

Репозиторий содержит **10 реальных открытых инициатив, рассчитанный WSJF, 6-панельный Streamlit dashboard, статус на одну страницу, сценарий трёх альтернатив, план изменений, тесты и ссылки на первоисточники**. Дата снимка: 05.12.2026.

- Аналитический отчёт: [LZ14_REPORT.md](LZ14_REPORT.md).
- Источники и WSJF: [portfolio.csv](../../data/lz14/portfolio.csv).
- Одностраничный статус: [STATUS.md](STATUS.md).
- Три решения и разговор: [SPONSOR_DIALOG.md](SPONSOR_DIALOG.md).
- Обучение и параллельный запуск: [CHANGE_PLAN.md](CHANGE_PLAN.md).

**Запуск:** из корня репозитория `pip install -r requirements-lz14.txt`, затем `streamlit run scripts/lz14_dashboard.py`; для проверки WSJF: `python scripts/lz14_wsjf.py` и `python -m pytest -q tests/test_lz14_portfolio.py`.

**Оговорки:** оценки WSJF экспертные; суммы сценария — допущения; факт бюджета ЛЗ3 неизвестен; внешняя UAT, переговоры, реальный пилот не утверждаются. DORA — исторический baseline 16.11.2026. Никаких медицинских персональных данных.
