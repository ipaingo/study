import os, re, sys
from reportlab.lib.pagesizes import A4
from reportlab.lib.units import cm
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.colors import HexColor
from reportlab.platypus import (SimpleDocTemplate, Paragraph, Spacer, Table,
                                TableStyle, Image, KeepTogether)
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont

regular = os.environ['DAIMON_CJK_FONT_REGULAR']
bold = os.environ['DAIMON_CJK_FONT_BOLD']
pdfmetrics.registerFont(TTFont('CJK', regular))
pdfmetrics.registerFont(TTFont('CJK-Bold', bold))
pdfmetrics.registerFontFamily('CJK', normal='CJK', bold='CJK-Bold',
                              italic='CJK', boldItalic='CJK-Bold')

styles = getSampleStyleSheet()
BODY = ParagraphStyle('Body', parent=styles['Normal'], fontName='CJK',
                      fontSize=10.5, leading=15.5, spaceAfter=6)
H1 = ParagraphStyle('H1', parent=BODY, fontName='CJK-Bold', fontSize=16,
                    leading=20, spaceBefore=6, spaceAfter=10)
H2 = ParagraphStyle('H2', parent=BODY, fontName='CJK-Bold', fontSize=13,
                    leading=17, spaceBefore=12, spaceAfter=6, keepWithNext=1)
META = ParagraphStyle('Meta', parent=BODY, fontName='CJK', fontSize=10,
                      textColor=HexColor('#444444'))
BULLET = ParagraphStyle('Bullet', parent=BODY, leftIndent=14, firstLineIndent=0,
                        bulletIndent=2)

def fmt(t):
    t = t.replace('**', '\x00').replace('*', '\x01')
    t = re.sub(r'\x00(.+?)\x00', r'<b>\1</b>', t)
    t = re.sub(r'\x01(.+?)\x01', r'<i>\1</i>', t)
    t = t.replace('`', '')
    return t

def build(md_path, pdf_path, title, charts_img=None):
    lines = open(md_path, encoding='utf-8').read().splitlines()
    story = []
    i = 0
    while i < len(lines):
        line = lines[i].rstrip()
        if not line.strip():
            i += 1
            continue
        if line.startswith('# '):
            story.append(Paragraph(fmt(line[2:]), H1))
            i += 1
        elif line.startswith('## '):
            story.append(Paragraph(fmt(line[3:]), H2))
            i += 1
        elif line.startswith('|'):
            tbl = []
            while i < len(lines) and lines[i].startswith('|'):
                tbl.append(lines[i]); i += 1
            rows = []
            for r in tbl:
                cells = [c.strip() for c in r.strip('|').split('|')]
                if all(set(c) <= set('-: ') for c in cells):
                    continue
                rows.append(cells)
            ncols = len(rows[0])
            avail = 17*cm
            data = []
            for ri, row in enumerate(rows):
                st = ParagraphStyle('tc', parent=BODY, fontSize=9.5, leading=13,
                                    spaceAfter=0)
                data.append([Paragraph(fmt(c), st) for c in row])
            t = Table(data, colWidths=[avail/ncols]*ncols)
            t.setStyle(TableStyle([
                ('FONTNAME', (0,0), (-1,0), 'CJK-Bold'),
                ('LINEABOVE', (0,0), (-1,0), 1.5, HexColor('#000000')),
                ('LINEBELOW', (0,0), (-1,0), 0.75, HexColor('#000000')),
                ('LINEBELOW', (0,-1), (-1,-1), 1.5, HexColor('#000000')),
                ('TOPPADDING', (0,0), (-1,-1), 4),
                ('BOTTOMPADDING', (0,0), (-1,-1), 4),
                ('VALIGN', (0,0), (-1,-1), 'TOP'),
            ]))
            story.append(Spacer(1, 4))
            story.append(t)
            story.append(Spacer(1, 8))
        elif re.match(r'^\d+\.\s', line.strip()):
            story.append(Paragraph(line.strip(), ParagraphStyle(
                'num', parent=BULLET, bulletIndent=0)))
            i += 1
        elif line.lstrip().startswith('- '):
            story.append(Paragraph('- ' + fmt(line.lstrip()[2:]), BULLET))
            i += 1
        else:
            story.append(Paragraph(fmt(line), BODY))
            i += 1
    if charts_img:
        img = Image(charts_img, width=16.2*cm, height=10.8*cm)
        story.insert(-1 if False else len(story), Spacer(1, 6))
        story.append(img)
        story.append(Paragraph('Рис. 1 - динамика метрик и активности по группам, показатели относительно контроля, лифты ARPU по сегментам.',
                               ParagraphStyle('cap', parent=BODY, fontSize=9,
                                              textColor=HexColor('#666666'))))
    def hf(canvas, doc):
        canvas.saveState()
        w, h = A4
        canvas.setFont('CJK', 8)
        canvas.setFillColor(HexColor('#666666'))
        canvas.drawCentredString(w/2, 1.2*cm, f'стр. {doc.page}')
        canvas.restoreState()
    doc = SimpleDocTemplate(pdf_path, pagesize=A4, title=title,
        topMargin=2.2*cm, bottomMargin=2*cm, leftMargin=2.5*cm, rightMargin=2*cm)
    doc.build(story, onFirstPage=hf, onLaterPages=hf)

base = '/Users/szime/git/study/продвинутые AB-тесты/дз 2'
build(f'{base}/Отчёт.md', f'{base}/Отчёт.pdf',
      'Проектная работа «Анализ эксперимента и принятие решения»',
      charts_img=f'{base}/charts.png')
build(f'{base}/Рабочий журнал.md', f'{base}/Рабочий журнал.pdf',
      'Рабочий журнал использования ИИ')
print('done')
