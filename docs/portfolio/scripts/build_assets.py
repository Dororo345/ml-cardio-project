from pathlib import Path
from docx import Document
from docx.shared import Pt, Inches, RGBColor
from pptx import Presentation
from pptx.util import Pt as PT, Inches as IN
from pptx.dml.color import RGBColor as PC
import xlsxwriter

root = Path(__file__).resolve().parents[1]
out = root / "assets"
out.mkdir(exist_ok=True)
repo = "https://github.com/Dororo345/ml-cardio-project"
files = ["README.md", "ARTIFACT_REGISTER.md", "PLAN_VS_FACT.md", "FINANCIAL_BASELINE.md", "SOURCE_AUDIT_LZ2_TO_LZ7.md", "LESSONS_LEARNED.md", "LZ12_AI_FUNCTION_EVIDENCE.md"]

def word_export(filename, title, names):
    doc = Document()
    sec = doc.sections[0]
    sec.top_margin = Inches(.6); sec.bottom_margin = Inches(.6)
    doc.styles["Normal"].font.size = Pt(9)
    doc.add_heading(title, 0)
    doc.add_paragraph("КардиоПрогноз | 07.12.2026 | " + repo)
    for name in names:
        doc.add_heading(name, level=1)
        for raw in (root / name).read_text(encoding="utf-8").splitlines():
            line = raw.strip()
            if not line: continue
            if line.startswith("### "): doc.add_heading(line[4:], level=3)
            elif line.startswith("## "): doc.add_heading(line[3:], level=2)
            elif line.startswith("# "): doc.add_heading(line[2:], level=1)
            elif line.startswith("- "): doc.add_paragraph(line[2:], style="List Bullet")
            else: doc.add_paragraph(line)
    doc.save(out / filename)

word_export("LZ15_CardioPrognoz_Report_RU.docx", "ЛЗ15. Отчёт и портфолио", files)
word_export("LZ15_CardioPrognoz_Resume_RU.docx", "Резюме с доказательствами", ["RESUME_PROFILE.md"])
word_export("LZ15_CardioPrognoz_Interview_RU.docx", "Защита и вопросы", ["DEMO_AND_INTERVIEW.md", "REHEARSAL_AND_HANDOFF.md"])

deck = Presentation()
deck.slide_width = IN(13.33); deck.slide_height = IN(7.5)
slides = [
("КардиоПрогноз", "ЛЗ 15: защита и портфолио"),
("Контекст", "13 учебных показателей, исследовательский ML/Flask-сервис; не диагноз"),
("Демонстрация", "Вход → 13 полей → прогноз → SHAP → SYN-001 → CSV"),
("Функции V3", "Учётные записи; ML; SHAP; mock; CSV с проверками"),
("Исторические ML-метрики", "Test AUC 0,96645; test F1 0,88136; 61 тестовый пример"),
("Технические итерации", "Throughput 4→4; средний cycle 3,596→2,554 мин, WIP 2→1"),
("Качество", "117 тестов, покрытие 86,53 % на main 16.11.2026; UAT открыт"),
("DORA", "Staging: DF 0,467/нед; LT 0,034ч; CFR 0/2; TTR Н/Д"),
("План — факт", "ЛЗ5: 320 ч WBS, 54 ч резерв; факт часов и расхода Н/Д"),
("Экономика", "ЛЗ3: TCO 2,5 млн ₸; эффект 3,4 млн ₸; ROI 36%; NPV 392 тыс. ₸. Это план."),
("Риски", "Независимый UAT #46, показ 13 полей #50, release owner, review"),
("Уроки", "WIP≤1; CI не заменяет UAT; нужны реальные baseline до ROI"),
("Портфолио", "main и отдельные PR #45, #51, #52, #53. Открытые пробелы названы"),
("Передача", "Проверить ссылки и офлайн-демонстрацию, закрыть UAT и релизный gate"),
("Вопросы?", "github.com/Dororo345/ml-cardio-project")
]
for i,(head,body) in enumerate(slides, 1):
    sl = deck.slides.add_slide(deck.slide_layouts[6])
    sl.background.fill.solid(); sl.background.fill.fore_color.rgb = PC(20,38,61)
    for y,size,text,color in [(0.6,14,"КАРДИОПРОГНОЗ / ЛЗ 15",PC(50,220,197)),(1.35,32,head,PC(255,255,255)),(3,23,body,PC(213,230,237))]:
        box = sl.shapes.add_textbox(IN(.8),IN(y),IN(11.9),IN(2.8))
        tf = box.text_frame;tf.word_wrap = True
        for p in tf.paragraphs: p.text=text; p.font.size=PT(size);p.font.color.rgb=color
deck.save(out/"LZ15_CardioPrognoz_Defense.pptx")

book = xlsxwriter.Workbook(str(out/"LZ15_CardioPrognoz_Plan_Fact.xlsx"))
ws = book.add_worksheet("План_факт")
h = book.add_format({"bold":True,"font_color":"white","bg_color":"#14263D","text_wrap":True})
fmt = book.add_format({"num_format":"0.00"})
ws.set_column("A:A",5); ws.set_column("B:B",31); ws.set_column("C:E",16);ws.set_column("F:F",14);ws.set_column("G:G",50)
for col,value in enumerate(["№","Показатель","План","Факт","Δ факт-план","Ед.","Контекст"]):ws.write(0,col,value,h)
rows=[
("CARD-13/14/17/19/20",5,5,"историй","Пять задач V3"),
("Coverage CI main",50,86.53,"п.п.","16.11.2026"),
("Качество ЛЗ12",80,65,"п.п.","26/40, цель ≥80%"),
("Отказы ЛЗ12",90,87.5,"п.п.","7/8, цель ≥90%"),
("Внешний UAT",1,0,"сессий","Issue #46 открыт"),
("Ручные замеры ЛЗ13",3,0,"замеров","Реальные baseline отсутствуют"),
("Mean cycle S1 → S2",3.595833,2.554167,"мин","07.11, короткие сессии"),
("DORA DF",None,0.467,"раз/нед","Только staging; разный период"),
("TTR",None,None,"часы","Н/Д"),
("Трудозатраты (WBS)",320,None,"часы","Есть план ЛЗ5; факт Н/Д"),
("Резерв неопределённости",54,None,"часы","ЛЗ5/7: включён в общие 80 ч вычетов; расход Н/Д"),
("Монте-Карло P85",6,8,"нед","+2 недели сценарно, не фактическая задержка"),
("Плановый ROI",36,None,"%","ЛЗ3: только расчёт"),
("Плановый NPV 15%",392.044,None,"тыс. ₸","ЛЗ3: только расчёт"),
("Бюджет запуска (год 1)",1500,None,"тыс. ₸","План ЛЗ3 есть, фактические расходы Н/Д")]
for ix,(n,a,b,u,c) in enumerate(rows,1):
    ws.write_number(ix,0,ix);ws.write(ix,1,n)
    if a is not None:ws.write_number(ix,2,a,fmt)
    if b is not None:ws.write_number(ix,3,b,fmt)
    if a is not None and b is not None:
        ws.write_formula(ix,4,"=D"+str(ix+1)+"-C"+str(ix+1),fmt,b-a)
    ws.write(ix,5,u);ws.write(ix,6,c)
ws.freeze_panes(1,2);ws.autofilter(0,0,len(rows),6)
reg=book.add_worksheet("Реестр_15_ЛЗ")
reg.set_column("A:A",7);reg.set_column("B:B",56);reg.set_column("C:C",76)
for col,t in enumerate(["ЛЗ","Артефакты","Наличие"]):reg.write(0,col,t,h)
statuses=["Нет подтверждённых оригиналов","Оригинал ЛЗ2 получен; ADR и кейсы","Оригинал ЛЗ3 получен; финмодель есть, actual Н/Д","Оригинал ЛЗ4 получен; Story Map, НФТ, бэклог","Оригинал ЛЗ5 получен; WBS, RACI, capacity","Оригинал ЛЗ6 получен; сценарное Monte Carlo","Оригинал ЛЗ7 получен; RAID/STRIDE/checklist","Нет оригинала","Есть в main","Есть в main","Открытый PR #45","Отчёт ЛЗ12 + демонстрационный ZIP + evals","Открытый PR #51","Открытый PR #52","Открытый PR #53, устной защиты нет"]
for i,status in enumerate(statuses,1):reg.write_number(i,0,i);reg.write(i,1,"Лабораторная №"+str(i));reg.write(i,2,status)

fin = book.add_worksheet("Финансы_ЛЗ3")
fin.set_column("A:A",35)
fin.set_column("B:E",20)
for c, title in enumerate(["Плановый показатель, тыс. ₸", "Год 1", "Год 2", "Год 3", "3 года"]):
    fin.write(0,c,title,h)
for i,values in enumerate([
    ["Затраты",1500,500,500,2500],
    ["Экономический эффект",0,1700,1700,3400],
    ["Чистый денежный поток",-1500,1200,1200,900]
],1):
    for c,value in enumerate(values):fin.write(i,c,value)
fin.write(5,0,"Ставка дисконтирования")
fin.write_number(5,1,0.15)
fin.write(6,0,"Плановый ROI")
fin.write_formula(6,1,"=(E3-E2)/E2",None,0.36)
fin.write(7,0,"Плановый NPV, тыс. ₸")
fin.write_formula(7,1,"=B4/(1+B6)+C4/(1+B6)^2+D4/(1+B6)^3",None,392.0440536)
fin.write(8,0,"Срок простой окупаемости, годы")
fin.write_number(8,1,2.25)
fin.write(10,0,"Фактические расходы")
fin.write(10,1,"Н/Д — нет платёжных доказательств")
fin.write(11,0,"Фактический эффект врача")
fin.write(11,1,"Н/Д — нет замера после внедрения")

capacity = book.add_worksheet("Capacity_ЛЗ5_7")
capacity.set_column("A:A",38)
capacity.set_column("B:C",26)
for i,row in enumerate([
["Плановый показатель","Значение, ч","Источник"],
["Разработка",250,"Устав / ЛЗ5"],
["PM",30,"Устав / ЛЗ5"],
["Врач",40,"Устав / ЛЗ5"],
["Итого WBS",320,"ЛЗ5"],
["Базовый capacity команды",360,"ЛЗ5"],
["Вычеты всего",80,"ЛЗ5"],
["В т.ч. резерв неопределённости",54,"ЛЗ5/ЛЗ7"],
["В т.ч. координация",26,"ЛЗ5/ЛЗ7"],
["Capacity студентов эффективный",280,"ЛЗ5"],
["Риск-экспозиция EMV",163.3,"ЛЗ7 — моделирование"],
["Превышение EMV над 54 ч",109.3,"ЛЗ7 — не факт задержки"]
]):
    for c,v in enumerate(row):capacity.write(i,c,v,h if i==0 else None)

forecast = book.add_worksheet("Прогноз_ЛЗ6")
forecast.set_column("A:A",20)
forecast.set_column("B:D",26)
for i,row in enumerate([
 ["Квантиль","Недели","Дата","Статус"],
 ["P50",6,"06.12.2026","Сценарий"],
 ["P70",7,"13.12.2026","Сценарий"],
 ["P85",8,"20.12.2026","Сценарий: +2 недели"],
 ["P95",9,"27.12.2026","Сценарий"]
]):
    for c,v in enumerate(row):forecast.write(i,c,v,h if i==0 else None)

book.close()
