"""Build the Russian submission report from the committed evidence and instructions."""
from pathlib import Path
import re
from urllib.parse import urljoin
from docx import Document
from docx.shared import Inches, Pt, RGBColor
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.enum.text import WD_ALIGN_PARAGRAPH

HERE = Path(__file__).resolve().parent
BASE = 'https://github.com/Dororo345/ml-cardio-project/blob/lz13/pm-assistant-20261204/'


def inline(p, text, source):
    text = text.replace('**', '').replace('`', '')
    pattern = r'\[([^\]]+)\]\(([^)]+)\)'
    offset = 0
    for m in re.finditer(pattern, text):
        p.add_run(text[offset:m.start()])
        label, url = m.groups()
        if not url.startswith(('https://', 'http://')):
            url = urljoin(BASE + str(source.relative_to(HERE.parents[1])), url)
        rel = p.part.relate_to(url, 'http://schemas.openxmlformats.org/officeDocument/2006/relationships/hyperlink', is_external=True)
        h = OxmlElement('w:hyperlink'); h.set(qn('r:id'), rel)
        r = OxmlElement('w:r'); props = OxmlElement('w:rPr')
        color=OxmlElement('w:color');color.set(qn('w:val'),'245B83');props.append(color)
        r.append(props); t=OxmlElement('w:t');t.text=label;r.append(t);h.append(r);p._p.append(h)
        offset=m.end()
    p.add_run(text[offset:])


def table(doc, rows, source):
    t = doc.add_table(rows=1, cols=len(rows[0]));t.style='Table Grid'
    t.autofit = False
    # Wider prose columns for requirement matrices and evidence.
    if len(rows[0]) == 4:
        widths = [0.35, 1.65, 1.6, 2.9] if rows[0][0] == '№' else [1.25, 1.15, 2.7, 1.4]
    elif len(rows[0]) == 3:
        widths=[1.45, 1.8, 3.25]
    else:
        widths=[6.5/len(rows[0])]*len(rows[0])
    for col, width in zip(t.columns, widths):
        col.width=Inches(width)
    borders=OxmlElement('w:tblBorders')
    for side in ('top','left','bottom','right','insideH','insideV'):
        b=OxmlElement('w:'+side);b.set(qn('w:val'),'single');b.set(qn('w:sz'),'4');b.set(qn('w:color'),'D9D9D9');borders.append(b)
    t._tbl.tblPr.append(borders)
    for cell, value in zip(t.rows[0].cells, rows[0]):
        inline(cell.paragraphs[0], value, source)
        sh=OxmlElement('w:shd');sh.set(qn('w:fill'),'E8EEF4');cell._tc.get_or_add_tcPr().append(sh)
    for row in rows[1:]:
        for cell, value in zip(t.add_row().cells, row):
            inline(cell.paragraphs[0], value, source)
    header=OxmlElement('w:tblHeader'); t.rows[0]._tr.get_or_add_trPr().append(header)
    for row in t.rows:
        no_split=OxmlElement('w:cantSplit');row._tr.get_or_add_trPr().append(no_split)
        for i,cell in enumerate(row.cells):
            cell.width=Inches(widths[i]);cell.vertical_alignment=0
            for p in cell.paragraphs:
                p.paragraph_format.space_after=Pt(4)
                p.paragraph_format.space_before=Pt(2)
                for r in p.runs:
                    r.font.size=Pt(10)
    doc.add_paragraph().paragraph_format.space_after=Pt(0)


def markdown(doc, filename, section_title):
    source=HERE/filename
    doc.add_heading(section_title,level=1)
    lines=source.read_text(encoding='utf-8').splitlines(); i=0; first=True; list_id=None
    while i<len(lines):
        line=lines[i]
        if not line.strip():
            i+=1;continue
        if first and line.startswith('# '):
            first=False;i+=1;continue
        first=False
        if line.startswith('```mermaid'):
            while i<len(lines) and (i==0 or not lines[i].startswith('```') or lines[i].startswith('```mermaid')):
                i+=1
            doc.add_picture(str(HERE/'architecture.png'),width=Inches(5.4))
            p=doc.add_paragraph('Рисунок 1 — архитектура PM-ассистента');p.alignment=WD_ALIGN_PARAGRAPH.CENTER
            i+=1;continue
        if line.startswith('```'):
            i+=1
            while i<len(lines) and not lines[i].startswith('```'):
                p=doc.add_paragraph(lines[i],style='Code')
                i+=1
            i+=1;continue
        if line.startswith('|') and i+1<len(lines) and re.match(r'^\|[-:| ]+\|$', lines[i+1]):
            rows=[[x.strip() for x in line.strip('|').split('|')]];i+=2
            while i<len(lines) and lines[i].startswith('|'):
                rows.append([x.strip() for x in lines[i].strip('|').split('|')]);i+=1
            table(doc,rows,source);continue
        if line.startswith('#'):
            n=len(line)-len(line.lstrip('#'));doc.add_heading(line.lstrip('# '),level=min(n,3))
        else:
            bullet=re.match(r'^(?:- |\d+\. )(.*)',line)
            p=doc.add_paragraph(style='List Bullet' if line.startswith('- ') else 'List Number' if bullet else None)
            if re.match(r'^\d+\. ',line):
                numbering=doc.part.numbering_part.element
                if line.startswith('1. ') or list_id is None:
                    abstract=numbering.xpath('./w:abstractNum[w:lvl/w:pStyle[@w:val="ListNumber"]]')[0]
                    num=numbering.add_num(int(abstract.get(qn('w:abstractNumId'))))
                    override=OxmlElement('w:lvlOverride');override.set(qn('w:ilvl'),'0')
                    start=OxmlElement('w:startOverride');start.set(qn('w:val'),'1');override.append(start);num.append(override)
                    list_id=num.numId
                num_pr=p._p.get_or_add_pPr().get_or_add_numPr();num_pr.get_or_add_numId().val=list_id;num_pr.get_or_add_ilvl().val=0
            inline(p,bullet.group(1) if bullet else line,source)
        i+=1


def build():
    d=Document(); sec=d.sections[0]
    sec.page_width=Inches(8.5);sec.page_height=Inches(11)
    sec.top_margin=sec.bottom_margin=sec.left_margin=sec.right_margin=Inches(1)
    for name in ['Normal','Title','Subtitle','Heading 1','Heading 2','Heading 3','List Bullet','List Number']:
        s=d.styles[name];s.font.name='Times New Roman';s.font.color.rgb=RGBColor(0,0,0)
        s.element.get_or_add_rPr().rFonts.set(qn('w:eastAsia'),'Times New Roman')
        s.font.size=Pt(12)
        s.paragraph_format.line_spacing=1.1;s.paragraph_format.space_after=Pt(6)
    d.styles['Title'].font.size=Pt(19)
    for name,size in [('Heading 1',15),('Heading 2',13),('Heading 3',12)]:
        d.styles[name].font.size=Pt(size);d.styles[name].paragraph_format.space_before=Pt(12)
        d.styles[name].paragraph_format.keep_with_next=True
    for border in d.styles['Title'].element.xpath('./w:pPr/w:pBdr/w:bottom'):
        border.set(qn('w:val'),'nil')
    for style in d.styles:
        for fonts in style.element.xpath('./w:rPr/w:rFonts'):
            for key in list(fonts.attrib):
                if 'theme' in key.lower():
                    del fonts.attrib[key]
            for key in ('ascii','hAnsi','eastAsia','cs'):
                fonts.set(qn('w:'+key),'Times New Roman')
    code=d.styles.add_style('Code',1);code.base_style=d.styles['Normal'];code.font.name='Times New Roman';code.font.size=Pt(10)
    code.paragraph_format.space_after=Pt(2);code.paragraph_format.line_spacing=1
    foot=sec.footer.paragraphs[0];foot.alignment=WD_ALIGN_PARAGRAPH.CENTER
    field=OxmlElement('w:fldSimple');field.set(qn('w:instr'),'PAGE');foot._p.append(field)
    d.core_properties.title='КардиоПрогноз — лабораторная работа №13'
    d.core_properties.subject='Собственный ИИ-ассистент менеджера проекта'
    d.add_heading('КардиоПрогноз: PM-ассистент',0)
    d.add_paragraph('Лабораторная работа №13',style='Subtitle')
    d.add_paragraph('Дисциплина: «Управление ИТ-проектами»\nТема: «Собственный ИИ-ассистент менеджера проекта»\nДата подготовки: 5 декабря 2026 года')
    d.add_heading('Результат и границы сдачи',1)
    d.add_paragraph('Реализован отдельный работающий Python-компонент. Он получает реальные данные GitHub, восстанавливает историю на конец периода, рассчитывает показатели, запускает бесплатную локальную Qwen и сохраняет проверяемые Markdown-черновики. Два исторических отчёта и текущий статус действительно сформированы и проверены в GitHub Actions. Существующие CI также прошли.')
    d.add_paragraph('Исходные три ручных замера до разработки отсутствуют. Экономия времени и окупаемость не доказаны. Независимая проверка человеком не выполнена. Делегированная техническая проверка ассистентом подтверждает 42 утверждения. Владелец разрешил merge, но GitHub отклонил его до одобрения другим участником с правом записи. Dispatch и cron требуют появления workflow в main и последующей проверки.')
    d.add_paragraph('Дополнительно включены три условные ручные попытки и модельный расчёт: 18 минут экономии на отчёт, 20 отчётов окупаемости при допущении о 6 часах разработки. Эти значения не являются реальными наблюдениями. Дополнительную рецензию подготовил ИИ, не независимый человек.')
    p=d.add_paragraph();inline(p,'[Pull Request №51](https://github.com/Dororo345/ml-cardio-project/pull/51). [Подтверждённый запуск PM-ассистента](https://github.com/Dororo345/ml-cardio-project/actions/runs/47362848560).',HERE/'EVIDENCE.md')
    d.add_heading('Состав отчёта',1)
    d.add_paragraph('1. Выбор процесса, архитектура и алгоритм. 2. Интеграция и воспроизведение. 3. Эксперимент и сплошная проверка. 4. Замеры и экономика. 5. Результаты CI и источники. 6. Соответствие 16 требованиям. 7. Делегированное завершение. 8. Модельные попытки и экономика. 9. Рецензия ИИ, защита и выводы.')
    d.add_page_break()
    markdown(d,'README.md','1. Процесс, архитектура, алгоритм и инструкция команды')
    markdown(d,'VERIFICATION.md','2. Эксперимент и проверка каждого утверждения')
    markdown(d,'MEASUREMENTS.md','3. Время, экономический эффект и окупаемость')
    markdown(d,'EVIDENCE.md','4. Фактические результаты и подтверждения GitHub')
    markdown(d,'REQUIREMENTS.md','5. Соответствие всем 16 пунктам методички')
    markdown(d,'DELEGATED_COMPLETION.md','6. Делегированное завершение и оставшиеся ограничения')
    markdown(d,'MODELLED_EXPERIMENT.md','7. Три условные ручные попытки и модельная экономика')
    markdown(d,'AI_REVIEW.md','8. Дополнительная рецензия ИИ')
    d.add_heading('9. Демонстрация и выводы',1)
    d.add_paragraph('На защите открыть PR №51, успешный PM run и его artifact. Затем показать Issue №14, PR №23, цепочку snapshot → facts → raw-ответ → audit → Markdown. В исходном S1-v1 показать реальную ошибку 4 вместо 0, сравнить с итоговым v4. Показать второй исторический отчёт и текущий статус. Полная пошаговая инструкция с командами находится в DEFENSE.md.')
    d.add_paragraph('Экономическая полезность пока не доказана. Ограничения замеров, обязательного ревью и запусков dispatch/schedule зафиксированы в разделе 6.')
    out=HERE/'CardioPrognoz_LZ13_Report_RU.docx';d.save(out);print(out)


if __name__=='__main__':
    build()
