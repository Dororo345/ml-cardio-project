"""LZ14: six sponsor/team panels, GitHub snapshot dated 05.12.2026."""
import csv,json,sys
from pathlib import Path
import pandas as pd
import streamlit as st

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from scripts.lz14_wsjf import calculate
snap=json.loads((ROOT/"data/lz14/snapshot.json").read_text(encoding="utf-8"))
a=json.loads((ROOT/"data/lz14/assumptions.json").read_text(encoding="utf-8"))
rows=calculate()
st.set_page_config(page_title="КардиоПрогноз | ЛЗ14",layout="wide")
st.title("КардиоПрогноз — портфель и статус")
st.caption("GitHub-снимок 05.12.2026, финансовая база ЛЗ3 добавлена 08.12.2026. Только синтетические данные.")
sponsor,team=st.tabs(["Спонсор: вехи, деньги, риски, зависимости","Команда: поток и DORA"])
with sponsor:
    st.subheader("1. Прогресс по вехам")
    st.dataframe(pd.DataFrame(snap["milestones"]),hide_index=True,use_container_width=True)
    st.progress(3/5,text="3 из 5 контрольных результатов подтверждены; не готовность к клиническому запуску")
    st.subheader("4. Бюджет: план/факт")
    c1,c2,c3=st.columns(3)
    c1.metric("План запуска из ЛЗ3, ₸",f'{snap["budget"]["planned_launch_kzt"]:,.0f}');c2.metric("Факт, ₸","Н/Д")
    c3.metric("Нормализованная цена месяца задержки, ₸ (ЛЗ3)",f'{a["annual_effect_kzt"]/12:,.0f}')
    st.dataframe(pd.DataFrame([
      {"Вариант":"A — перенос","Дата":"09.01.2027","Затраты/потеря, ₸":round(a["annual_effect_kzt"]/12,2),"Часы":"0 доп.ч","Последствие":"−4 недели эффекта"},
      {"Вариант":"B — объём","Дата":"12.12.2026*","Затраты/потеря, ₸":0,"Часы":"−40 ч PDF/FastAPI","Последствие":"Откладываются необязательные функции"},
      {"Вариант":"C — ресурс","Дата":"12.12.2026*","Затраты/потеря, ₸":a["extra_paid_hours"]*a["rate_per_hour_kzt"],"Часы":"+50 ч оплачено → 40 ч эффективно","Последствие":"Дополнительный бюджет"}]),hide_index=True,use_container_width=True)
    st.caption("*Только при UAT/ИБ. Экономика из прогнозной модели ЛЗ3: TCO 2,5 млн ₸/3 года; эффект 1,7 млн ₸ со второго года; ROI 36%, NPV ≈392 тыс. ₸. Факт затрат Н/Д. Часы и коэффициент 80% — допущения. CoD не является доказанной кассовой потерей.")
    st.subheader("5. Топ-рисков")
    risks=pd.DataFrame(snap["risks"]);risks["Балл"]=risks["P"]*risks["I"]
    st.dataframe(risks.sort_values("Балл",ascending=False),hide_index=True,use_container_width=True)
    st.subheader("6. Зависимости")
    st.dataframe(pd.DataFrame(snap["dependencies"]),hide_index=True,use_container_width=True)
with team:
    st.subheader("2. Поток GitHub Issues")
    i=snap["issues"];p=snap["prs"]
    x,y,z,w=st.columns(4)
    x.metric("Issues всего",i["total"]);y.metric("Закрыто",i["closed"])
    z.metric("Открыто",i["open"]);w.metric("PR merged",p["merged"])
    hist=pd.DataFrame(snap["throughput"]).set_index("week")
    st.bar_chart(hist["closed"],height=240)
    st.caption("PR исключены из Issues; это факты GitHub на дату снимка, не длительность story points.")
    st.subheader("3. DORA — baseline 16.11.2026, не сегодняшний")
    d=snap["dora"];x,y,z,w=st.columns(4)
    x.metric("DF / неделю",d["df"]);y.metric("LT, ч (median)",d["lt"])
    z.metric("CFR % (0 из 1)",d["cfr"]);w.metric("TTR","Н/Д")
    st.warning("Единственный deployment в ЭФЕМЕРНОМ учебном staging; выборка недостаточна для вывода о надёжности. Для нового DORA пересчитайте scripts/dora.py.")
st.divider()
st.subheader("WSJF — 10 инициатив, WIP = 3 (#47, #50, #48)")
df=pd.DataFrame(rows);df.insert(0,"rank",range(1,11))
st.dataframe(df[["rank","issue_id","initiative","value","urgency","risk_reduction","job_size","cod","wsjf","issue_url"]].round(3),hide_index=True,use_container_width=True)
st.caption("Оценки относительные экспертные; обязательный UAT #46 не исключается даже при более низком WSJF.")
