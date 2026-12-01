# -*- coding: utf-8 -*-
"""
Генератор файла шага 3 ДЗ 5: «Прогноз ARR и пайплайна, экономика модели».
Все вычисления — формулами Excel со ссылками между листами (без констант-дублей).
Версия 2: исправления по проверке 3 (Kimi K3):
- ABM исключён из сумм MQL/SQL (12 вовлечённых аккаунтов — не MQL, убрана цепочка #VALUE!);
- экономика крупночековых каналов считается по их ACV, бленды — по средневзвешенному ACV;
- LTV основной = ДЗ 3 (горизонт 3 года, 3,6 млн ₽); LTV через 1/churn — верхняя граница;
- добавлены оговорки: лаг контента, единое p, пересечение email-когорты, методика payback Q1.
"""
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.utils import get_column_letter

MONEY = '#,##0" ₽"'
PCT = '0%'
NUM1 = '#,##0.0'
MONTHS = '#,##0.0" мес"'

BOLD = Font(bold=True)
TITLE = Font(bold=True, size=13)
HEAD_FILL = PatternFill('solid', fgColor='DCE6F1')
BLOCK_FILL = PatternFill('solid', fgColor='F2F2F2')
THIN = Border(*[Side(style='thin', color='BFBFBF')] * 4)
WRAP = Alignment(wrap_text=True, vertical='top')

wb = Workbook()

# ---------------------------------------------------------------- helpers
def style_header(ws, row, cols):
    for c in cols:
        cell = ws.cell(row=row, column=c)
        cell.font = BOLD
        cell.fill = HEAD_FILL
        cell.border = THIN
        cell.alignment = WRAP

def block_title(ws, row, text):
    cell = ws.cell(row=row, column=1, value=text)
    cell.font = BOLD
    cell.fill = BLOCK_FILL

def borders(ws, r1, r2, c1, c2):
    for r in range(r1, r2 + 1):
        for c in range(c1, c2 + 1):
            ws.cell(row=r, column=c).border = THIN
            if ws.cell(row=r, column=c).alignment.wrap_text is not True:
                ws.cell(row=r, column=c).alignment = WRAP

# ================================================================ Лист 1: Входные данные
ws = wb.active
ws.title = 'Входные данные'

ws['A1'] = 'Входные данные и допущения — кейс СКЛАДИО (шаг 3 ДЗ 5)'
ws['A1'].font = TITLE

block_title(ws, 3, 'Параметры бизнеса и модели')
rows = [
    (4,  'ACV крупных сделок (Конференция, ABM), ₽/год', 2500000, MONEY,
         'допущение: нижняя граница диапазона ДЗ 2 (2,5–3 млн); кейс даёт лишь «чек выше среднего»'),
    (5,  'ACV стандартный (остальные каналы), ₽/год', 1500000, MONEY, 'кейс'),
    (6,  'Цикл сделки, мес', 3.5, NUM1, 'кейс'),
    (7,  'Валовая маржа (основной метод, ДЗ 3)', 0.80, PCT, 'ДЗ 3'),
    (8,  'Churn годовой', 0.15, PCT, 'допущение ДЗ 3'),
    (9,  'Срок жизни клиента (1/churn), лет', '=1/B8', NUM1,
         'формула: 1 / churn; верхняя граница — линейный горизонт без дисконтирования'),
    (10, 'Стоимость продаж на сделку, ₽', 150000, MONEY, 'ДЗ 2'),
    (11, 'Валовая маржа (альтернативный метод, ДЗ 2)', 0.75, PCT, 'ДЗ 2'),
    (12, 'Срок жизни клиента (альтернативный метод, ДЗ 2), лет', 4, NUM1, 'ДЗ 2'),
    (13, 'p(закрытия потенциальной сделки пайплайна)', 0.20, PCT,
         'проверенное допущение из верификации ДЗ 4, диапазон 15–20%; для свежих SQL когорты Q2 — верхняя граница'),
    (14, 'Годовой план SQL (ДЗ 3)', 644, '#,##0', 'ДЗ 3'),
]
for r, label, val, fmt, comment in rows:
    ws.cell(row=r, column=1, value=label)
    c = ws.cell(row=r, column=2, value=val)
    c.number_format = fmt
    ws.cell(row=r, column=3, value=comment)

block_title(ws, 15, 'Допущения по рычагам Q2 (из 02_Решения_и_гипотезы)')
rows = [
    (16, 'Коэф. стоимости SQL вебинаров (Г1: двойная квалификация, −30% потока)', 1.4, NUM1,
         'допущение: отсев нецелевых MQL поднимает стоимость целевого SQL; база 12% — бленд, не целевых'),
    (17, 'Коэф. стоимости SQL конференции (Г4: формат «доклад + ROI», отбор состава)', 0.6, NUM1,
         'допущение без прямой опоры в данных — целевое значение Г4 (помечено в проверке 2)'),
    (18, 'Эффект email-нуртуринга, доп. SQL/кв (Г3: +2 п.п. к CR прогреваемых когорт)', 5, '#,##0',
         'допущение: 2 п.п. от базы реактивации Q1; возможно частичное пересечение с MQL контента/вебинаров'),
    (19, 'Upside ABM, сделок (Г5, справочно — в базовый прогноз НЕ включать)', 1, '#,##0',
         'высокорисковая гипотеза, учитывается только как сценарий'),
]
for r, label, val, fmt, comment in rows:
    ws.cell(row=r, column=1, value=label)
    c = ws.cell(row=r, column=2, value=val)
    c.number_format = fmt
    ws.cell(row=r, column=3, value=comment)

block_title(ws, 20, 'Распределение закрытий по кварталам (цикл сделки 3,5 мес)')
rows = [
    (21, 'Доля закрытий пайплайна Q1 в Q2', 0.60, PCT,
         'допущение: пайплайн Q1 зрелый, большинство закрывается в следующем квартале'),
    (22, 'Доля закрытий пайплайна Q1 в Q3', '=1-B21', PCT, 'формула: остаток'),
    (23, 'Доля закрытий когорты Q2 в Q3', 0.70, PCT,
         'допущение: SQL начала квартала успевают закрыться в Q3, поздние — в Q4 '
         '(из равномерного входа при цикле 3,5 мес выходит ~75/25 — допущение в допустимых границах)'),
    (24, 'Доля закрытий когорты Q2 в Q4', '=1-B23', PCT, 'формула: остаток'),
]
for r, label, val, fmt, comment in rows:
    ws.cell(row=r, column=1, value=label)
    c = ws.cell(row=r, column=2, value=val)
    c.number_format = fmt
    ws.cell(row=r, column=3, value=comment)

block_title(ws, 26, 'Факт Q1 (кейс модуля 4)')
headers = ['Канал', 'Бюджет факт, ₽', 'MQL факт', 'CR MQL→SQL факт', 'SQL факт',
           'Стоимость SQL, ₽', 'Сделки факт', 'Пайплайн (потенц. сделки)']
for i, h in enumerate(headers, start=1):
    ws.cell(row=27, column=i, value=h)
style_header(ws, 27, range(1, 9))

fact = [
    ('Директ',      3200000, 210, 0.34, 4, 8),
    ('Вебинары',    4500000, 620, 0.12, 1, 11),
    ('Контент',     2100000, 180, 0.41, 3, 9),
    ('Конференция', 5000000, 40,  0.55, 2, 6),
    ('ABM',         2300000, '12 вовлечённых акк.', None, 1, 4),
    ('Email',        400000, 'реактивация', None, 3, 7),
]
r0 = 28
for i, (name, bud, mql, cr, deals, pipe) in enumerate(fact):
    r = r0 + i
    ws.cell(row=r, column=1, value=name)
    ws.cell(row=r, column=2, value=bud).number_format = MONEY
    ws.cell(row=r, column=3, value=mql)
    if cr is not None:
        ws.cell(row=r, column=4, value=cr).number_format = PCT
    else:
        ws.cell(row=r, column=4, value='н/д')
    if name in ('Email', 'ABM'):
        # ABM: 12 вовлечённых аккаунтов — не MQL и не SQL по воронке, в суммы не входят (проверка 3)
        ws.cell(row=r, column=5, value='н/д')
        ws.cell(row=r, column=6, value='н/д')
    else:
        ws.cell(row=r, column=5, value=f'=C{r}*D{r}').number_format = NUM1
        ws.cell(row=r, column=6, value=f'=B{r}/E{r}').number_format = MONEY
    ws.cell(row=r, column=7, value=deals)
    ws.cell(row=r, column=8, value=pipe)

r = 34
ws.cell(row=r, column=1, value='Итого').font = BOLD
ws.cell(row=r, column=2, value='=SUM(B28:B33)').number_format = MONEY
ws.cell(row=r, column=3, value='=SUM(C28:C33)')  # текст ABM/Email игнорируется → 1 050
ws.cell(row=r, column=5, value='=SUM(E28:E33)').number_format = NUM1  # только 4 канала воронки
ws.cell(row=r, column=6, value='=B34/E34').number_format = MONEY
ws.cell(row=r, column=7, value='=SUM(G28:G33)')
ws.cell(row=r, column=8, value='=SUM(H28:H33)')
for c in range(1, 9):
    ws.cell(row=r, column=c).font = BOLD
borders(ws, 27, 34, 1, 8)
ws['A35'] = ('Итоги MQL (1 050) и SQL (~242) — только по четырём каналам воронки; ABM (12 вовлечённых аккаунтов) '
             'и Email (реактивация) учтены в бюджете, сделках и пайплайне, но не в MQL/SQL — уровни учёта не смешиваются.')
ws['A35'].alignment = WRAP

block_title(ws, 37, 'План бюджета Q2 (из 02_Решения_и_гипотезы, совпадает с планом ДЗ 4)')
ws.cell(row=38, column=1, value='Канал')
ws.cell(row=38, column=2, value='Бюджет Q2, ₽')
style_header(ws, 38, range(1, 3))
plan = [('Директ', 2500000), ('Вебинары', 3800000), ('Контент', 3500000),
        ('Конференция', 3000000), ('ABM', 1800000), ('Email', 900000), ('Резерв', 2000000)]
for i, (name, bud) in enumerate(plan):
    r = 39 + i
    ws.cell(row=r, column=1, value=name)
    ws.cell(row=r, column=2, value=bud).number_format = MONEY
ws.cell(row=46, column=1, value='Итого').font = BOLD
ws.cell(row=46, column=2, value='=SUM(B39:B45)').number_format = MONEY
ws.cell(row=46, column=2).font = BOLD
borders(ws, 38, 46, 1, 2)

for col, w in zip('ABCDEFGH', [58, 16, 12, 14, 12, 16, 12, 18]):
    ws.column_dimensions[col].width = w
ws.column_dimensions['C'].width = 60
ws.column_dimensions['C'].alignment = WRAP

IN = "'Входные данные'"
# строки плана Q2 во «Входных данных»: Директ 39 ... Резерв 45
PLAN_ROW = {'Директ': 39, 'Вебинары': 40, 'Контент': 41, 'Конференция': 42,
            'ABM': 43, 'Email': 44, 'Резерв': 45}
FACT_ROW = {'Директ': 28, 'Вебинары': 29, 'Контент': 30, 'Конференция': 31,
            'ABM': 32, 'Email': 33}

# ================================================================ Лист 2: Смета пайплайна Q1
ws = wb.create_sheet('Смета пайплайна Q1')
ws['A1'] = 'Смета пайплайна: выход потенциальных сделок Q1 в ARR будущих кварталов'
ws['A1'].font = TITLE
ws['A2'] = ('Столбец «SQL в пайплайне» кейса трактуется как потенциальные сделки (оговорка из 01_Анализ). '
            'Email — реактивация: атрибуция сделок к каналу условная ⚠️.')
ws['A2'].alignment = WRAP

headers = ['Канал', 'Потенц. сделки (пайплайн Q1)', 'ACV, ₽', 'p(закрытия)',
           'Ожид. сделки', 'Ожид. ARR, ₽', 'Закрытия в Q2, ARR ₽', 'Закрытия в Q3, ARR ₽']
for i, h in enumerate(headers, start=1):
    ws.cell(row=4, column=i, value=h)
style_header(ws, 4, range(1, 9))

channels = ['Директ', 'Вебинары', 'Контент', 'Конференция', 'ABM', 'Email']
for i, name in enumerate(channels):
    r = 5 + i
    src = FACT_ROW[name]
    ws.cell(row=r, column=1, value=name)
    ws.cell(row=r, column=2, value=f'={IN}!H{src}')
    ws.cell(row=r, column=3,
            value=f'=IF(OR(A{r}="Конференция",A{r}="ABM"),{IN}!$B$4,{IN}!$B$5)').number_format = MONEY
    ws.cell(row=r, column=4, value=f'={IN}!$B$13').number_format = PCT
    ws.cell(row=r, column=5, value=f'=B{r}*D{r}').number_format = NUM1
    ws.cell(row=r, column=6, value=f'=E{r}*C{r}').number_format = MONEY
    ws.cell(row=r, column=7, value=f'=F{r}*{IN}!$B$21').number_format = MONEY
    ws.cell(row=r, column=8, value=f'=F{r}*{IN}!$B$22').number_format = MONEY
r = 11
ws.cell(row=r, column=1, value='Итого').font = BOLD
for c, fmt in [(2, '#,##0'), (5, NUM1), (6, MONEY), (7, MONEY), (8, MONEY)]:
    col = get_column_letter(c)
    ws.cell(row=r, column=c, value=f'=SUM({col}5:{col}10)').number_format = fmt
for c in range(1, 9):
    ws.cell(row=r, column=c).font = BOLD
borders(ws, 4, 11, 1, 8)
ws['A13'] = ('Примечание: p = 20% — допущение из верификации ДЗ 4 (диапазон 15–20%); применено и к зрелому пайплайну Q1 '
             '(для него это, скорее, заниженная оценка). Эти сделки приходят без новых маркетинговых затрат — '
             'структурный рычаг прогноза.')
ws['A13'].alignment = WRAP
for col, w in zip('ABCDEFGH', [16, 22, 14, 12, 12, 16, 18, 18]):
    ws.column_dimensions[col].width = w

SMETA = "'Смета пайплайна Q1'"

# ================================================================ Лист 3: Когорта Q2
ws = wb.create_sheet('Когорта Q2')
ws['A1'] = 'Когорта Q2: план бюджета → SQL → сделки → ARR (закрытия в Q3–Q4, цикл 3,5 мес)'
ws['A1'].font = TITLE
ws['A2'] = ('Базовая стоимость SQL — факт Q1 (ссылки на «Входные данные»); коэффициенты рычагов Г1/Г4 — из плана Q2. '
            'Резерв 2,0 млн не распределяется до ревью конца Q2.')
ws['A2'].alignment = WRAP

headers = ['Канал', 'Бюджет Q2, ₽', 'Ст. SQL базовая (факт Q1), ₽', 'Коэф. рычага',
           'Ст. SQL план, ₽', 'SQL план', 'Ожид. сделки', 'Ожид. ARR, ₽',
           'Закрытия в Q3, ARR ₽', 'Закрытия в Q4, ARR ₽']
for i, h in enumerate(headers, start=1):
    ws.cell(row=4, column=i, value=h)
style_header(ws, 4, range(1, 11))

for i, name in enumerate(['Директ', 'Вебинары', 'Контент', 'Конференция']):
    r = 5 + i
    kf = {'Директ': '1', 'Вебинары': f'={IN}!$B$16', 'Контент': '1',
          'Конференция': f'={IN}!$B$17'}[name]
    ws.cell(row=r, column=1, value=name)
    ws.cell(row=r, column=2, value=f'={IN}!B{PLAN_ROW[name]}').number_format = MONEY
    ws.cell(row=r, column=3, value=f'={IN}!F{FACT_ROW[name]}').number_format = MONEY
    ws.cell(row=r, column=4, value=kf).number_format = NUM1
    ws.cell(row=r, column=5, value=f'=C{r}*D{r}').number_format = MONEY
    ws.cell(row=r, column=6, value=f'=B{r}/E{r}').number_format = NUM1
    ws.cell(row=r, column=7, value=f'=F{r}*{IN}!$B$13').number_format = NUM1
    ws.cell(row=r, column=8,
            value=f'=G{r}*IF(OR(A{r}="Конференция",A{r}="ABM"),{IN}!$B$4,{IN}!$B$5)').number_format = MONEY
    ws.cell(row=r, column=9, value=f'=H{r}*{IN}!$B$23').number_format = MONEY
    ws.cell(row=r, column=10, value=f'=H{r}*{IN}!$B$24').number_format = MONEY

# ABM — база без сделок (Г5 — upside)
r = 9
ws.cell(row=r, column=1, value='ABM')
ws.cell(row=r, column=2, value=f'={IN}!B{PLAN_ROW["ABM"]}').number_format = MONEY
for c, v in [(3, 'н/д'), (4, 'н/д'), (5, 'н/д'), (6, 'н/д')]:
    ws.cell(row=r, column=c, value=v)
ws.cell(row=r, column=7, value=0).number_format = NUM1
ws.cell(row=r, column=8, value=f'=G{r}*{IN}!$B$4').number_format = MONEY
ws.cell(row=r, column=9, value=f'=H{r}*{IN}!$B$23').number_format = MONEY
ws.cell(row=r, column=10, value=f'=H{r}*{IN}!$B$24').number_format = MONEY

# Email — эффект нуртуринга
r = 10
ws.cell(row=r, column=1, value='Email')
ws.cell(row=r, column=2, value=f'={IN}!B{PLAN_ROW["Email"]}').number_format = MONEY
for c, v in [(3, 'н/д'), (4, 'н/д'), (5, 'н/д')]:
    ws.cell(row=r, column=c, value=v)
ws.cell(row=r, column=6, value=f'={IN}!$B$18').number_format = NUM1
ws.cell(row=r, column=7, value=f'=F{r}*{IN}!$B$13').number_format = NUM1
ws.cell(row=r, column=8, value=f'=G{r}*{IN}!$B$5').number_format = MONEY
ws.cell(row=r, column=9, value=f'=H{r}*{IN}!$B$23').number_format = MONEY
ws.cell(row=r, column=10, value=f'=H{r}*{IN}!$B$24').number_format = MONEY

# Резерв
r = 11
ws.cell(row=r, column=1, value='Резерв')
ws.cell(row=r, column=2, value=f'={IN}!B{PLAN_ROW["Резерв"]}').number_format = MONEY
for c in range(3, 11):
    ws.cell(row=r, column=c, value='—' if c < 7 else 0)
    if c >= 8:
        ws.cell(row=r, column=c).number_format = MONEY
ws.cell(row=r, column=7).number_format = NUM1

r = 12
ws.cell(row=r, column=1, value='Итого').font = BOLD
ws.cell(row=r, column=2, value='=SUM(B5:B11)').number_format = MONEY
ws.cell(row=r, column=6, value='=SUM(F5:F11)').number_format = NUM1
ws.cell(row=r, column=7, value='=SUM(G5:G11)').number_format = NUM1
ws.cell(row=r, column=8, value='=SUM(H5:H11)').number_format = MONEY
ws.cell(row=r, column=9, value='=SUM(I5:I11)').number_format = MONEY
ws.cell(row=r, column=10, value='=SUM(J5:J11)').number_format = MONEY
for c in range(1, 11):
    ws.cell(row=r, column=c).font = BOLD
borders(ws, 4, 12, 1, 11)
ws['A14'] = ('Оговорки модели (по проверке 3): (1) контент масштабируется линейно (+67% бюджета при той же стоимости '
             'SQL) — лаг эффекта 3–6 мес и предельная отдача не учтены, оценка SQL контента (~123) — верхняя; '
             '(2) p = 20% едино для свежих SQL — оптимистично, для когорты Q2 реалистичнее нижняя граница 15%; '
             '(3) email: +5 SQL — допущение Г3, возможно частичное пересечение с MQL контента/вебинаров '
             '(риск двойного учёта ≤ 1,5 млн ₽ ARR); (4) ABM: 0 сделок в базе — выход 4 крупных сделок пайплайна '
             'не подтверждён (Г5, высокий риск).')
ws['A14'].alignment = WRAP
for col, w in zip('ABCDEFGHIJ', [14, 14, 20, 12, 14, 10, 12, 15, 17, 17]):
    ws.column_dimensions[col].width = w

KOG = "'Когорта Q2'"

# ================================================================ Лист 4: Мост ARR
ws = wb.create_sheet('Мост ARR')
ws['A1'] = 'Мост ARR: все известные источники нового ARR по кварталам'
ws['A1'].font = TITLE

block_title(ws, 3, 'Блок 1. Закрытия Q1 (факт)')
for i, h in enumerate(['Канал', 'Сделки факт', 'ACV, ₽', 'ARR, ₽'], start=1):
    ws.cell(row=4, column=i, value=h)
style_header(ws, 4, range(1, 5))
for i, name in enumerate(channels):
    r = 5 + i
    src = FACT_ROW[name]
    ws.cell(row=r, column=1, value=name)
    ws.cell(row=r, column=2, value=f'={IN}!G{src}')
    ws.cell(row=r, column=3,
            value=f'=IF(OR(A{r}="Конференция",A{r}="ABM"),{IN}!$B$4,{IN}!$B$5)').number_format = MONEY
    ws.cell(row=r, column=4, value=f'=B{r}*C{r}').number_format = MONEY
r = 11
ws.cell(row=r, column=1, value='Итого').font = BOLD
ws.cell(row=r, column=2, value='=SUM(B5:B10)').font = BOLD
ws.cell(row=r, column=4, value='=SUM(D5:D10)').number_format = MONEY
ws.cell(row=r, column=4).font = BOLD
borders(ws, 4, 11, 1, 4)

block_title(ws, 13, 'Блок 2. Сводка нового ARR по кварталам')
for i, h in enumerate(['Источник / квартал', 'ARR, ₽', 'Состав'], start=1):
    ws.cell(row=14, column=i, value=h)
style_header(ws, 14, range(1, 4))
ws.cell(row=15, column=1, value='Q1 — закрытия факт')
ws.cell(row=15, column=2, value='=D11').number_format = MONEY
ws.cell(row=15, column=3, value='14 сделок Q1')
ws.cell(row=16, column=1, value='Q2 — выход пайплайна Q1')
ws.cell(row=16, column=2, value=f'={SMETA}!G11').number_format = MONEY
ws.cell(row=16, column=3, value='60% сделок пайплайна Q1')
ws.cell(row=17, column=1, value='Q3 — пайплайн Q1 + когорта Q2')
ws.cell(row=17, column=2, value=f'={SMETA}!H11+{KOG}!I12').number_format = MONEY
ws.cell(row=17, column=3, value='40% пайплайна Q1 + 70% когорты Q2')
ws.cell(row=18, column=1, value='Q4 — когорта Q2')
ws.cell(row=18, column=2, value=f'={KOG}!J12').number_format = MONEY
ws.cell(row=18, column=3, value='30% когорты Q2 (когорты Q3–Q4 не планировались)')
r = 19
ws.cell(row=r, column=1, value='Итого известные источники').font = BOLD
ws.cell(row=r, column=2, value='=SUM(B15:B18)').number_format = MONEY
ws.cell(row=r, column=2).font = BOLD
borders(ws, 14, 19, 1, 3)

block_title(ws, 21, 'Блок 3. Сравнение с целями')
for i, h in enumerate(['Цель', 'Значение, ₽', 'Прогноз, ₽', 'Дельта, ₽', 'Статус'], start=1):
    ws.cell(row=22, column=i, value=h)
style_header(ws, 22, range(1, 6))
ws.cell(row=23, column=1, value='Цель А: +72 млн ₽ нового ARR (трактовка ДЗ 3)')
ws.cell(row=23, column=2, value=72000000).number_format = MONEY
ws.cell(row=23, column=3, value='=B19').number_format = MONEY
ws.cell(row=23, column=4, value='=C23-B23').number_format = MONEY
ws.cell(row=23, column=5, value='=IF(C23>=B23,"✓ выполняется с запасом","✗ не достигается")')
ws.cell(row=24, column=1, value='Цель Б: +180 млн ₽ нового ARR (трактовка ДЗ 1/2)')
ws.cell(row=24, column=2, value=180000000).number_format = MONEY
ws.cell(row=24, column=3, value='=B19').number_format = MONEY
ws.cell(row=24, column=4, value='=C24-B24').number_format = MONEY
ws.cell(row=24, column=5, value='=IF(C24>=B24,"✓ выполняется","✗ не достигается без когорт Q3–Q4")')
borders(ws, 22, 24, 1, 5)
ws['A26'] = ('Оговорки: план существует только на Q2, поэтому прогноз — нижняя граница (когорты Q3–Q4 не учтены). '
             'Upside ABM (Г5: 1 сделка × 2,5 млн ₽) в базу не включён; резерв 2,0 млн ₽ даст дополнительный объём '
             'после ревью конца Q2. Чувствительность: статус цели А держится на связке допущений (ACV крупных '
             '2,5 млн ₽, p = 20%, коэф. конференции ×0,6) — при их ужатии запас ~47 млн сокращается, в презентацию '
             'вывод брать с этой оговоркой.')
ws['A26'].alignment = WRAP
for col, w in zip('ABCDE', [46, 15, 15, 15, 34]):
    ws.column_dimensions[col].width = w

MOST = "'Мост ARR'"

# ================================================================ Лист 5: Экономика
ws = wb.create_sheet('Экономика')
ws['A1'] = 'Экономика модели: LTV, CAC по каналам, payback — текущий vs целевой'
ws['A1'].font = TITLE

block_title(ws, 3, 'Блок 1. LTV и средний ACV когорт')
ltv_rows = [
    (4, 'Валовая прибыль на клиента в год (стандартный ACV), ₽', f'={IN}!B5*{IN}!B7', MONEY,
        'ACV × маржа 80% (ДЗ 3)'),
    (5, 'Валовая прибыль на клиента в месяц (стандартный ACV), ₽', '=B4/12', MONEY, ''),
    (6, 'Горизонт LTV (ДЗ 3), лет', 3, NUM1, 'ДЗ 3: «LTV по валовой марже за три года»'),
    (7, 'LTV (основной, ДЗ 3: горизонт 3 года), ₽', '=B4*B6', MONEY,
        '= 3,6 млн ₽ — согласовано с ДЗ 3 (проверка 3)'),
    (8, 'LTV (верхняя граница: срок жизни 1/churn = 6,7 года), ₽', f'={IN}!B5*{IN}!B7*{IN}!B9', MONEY,
        'линейный горизонт без дисконтирования — использовать с оговоркой'),
    (9, 'LTV (альтернативный метод ДЗ 2: маржа 75% × 4 года), ₽', f'={IN}!B5*{IN}!B11*{IN}!B12', MONEY,
        'для сравнения'),
    (10, 'Средний ACV когорты Q1 (сделки факт + выход пайплайна), ₽',
        f'=({MOST}!D11+{SMETA}!F11)/({IN}!G34+{SMETA}!E11)', MONEY,
        'взвешено по каналам, включая крупные сделки конференции/ABM'),
    (11, 'Средний ACV когорты Q2 (план), ₽', f'={KOG}!H12/{KOG}!G12', MONEY,
        'взвешено по каналам плана Q2'),
]
for r, label, val, fmt, comment in ltv_rows:
    ws.cell(row=r, column=1, value=label)
    ws.cell(row=r, column=2, value=val).number_format = fmt
    ws.cell(row=r, column=3, value=comment)

block_title(ws, 13, 'Блок 2. CAC по каналам после корректировок (план Q2)')
headers = ['Канал', 'Бюджет Q2, ₽', 'Ожид. сделки', 'Маркетинговый CAC, ₽',
           'Полный CAC, ₽', 'CAC payback, мес', 'LTV/CAC']
for i, h in enumerate(headers, start=1):
    ws.cell(row=14, column=i, value=h)
style_header(ws, 14, range(1, 8))
for i, name in enumerate(channels):
    r = 15 + i
    kr = 5 + i
    ws.cell(row=r, column=1, value=name)
    ws.cell(row=r, column=2, value=f'={KOG}!B{kr}').number_format = MONEY
    ws.cell(row=r, column=3, value=f'={KOG}!G{kr}').number_format = NUM1
    if name == 'ABM':
        for c in range(4, 8):
            ws.cell(row=r, column=c, value='н/д (0 сделок в базе)')
    else:
        # payback и LTV/CAC — по ACV самого канала (проверка 3: у конференции чек 2,5 млн ₽)
        acv = f'IF(OR(A{r}="Конференция",A{r}="ABM"),{IN}!$B$4,{IN}!$B$5)'
        ws.cell(row=r, column=4, value=f'=B{r}/C{r}').number_format = MONEY
        ws.cell(row=r, column=5, value=f'=D{r}+{IN}!$B$10').number_format = MONEY
        ws.cell(row=r, column=6, value=f'=E{r}/({acv}*{IN}!$B$7/12)').number_format = MONTHS
        ws.cell(row=r, column=7, value=f'=({acv}*{IN}!$B$7*{IN}!$B$9)/E{r}').number_format = NUM1
r = 21
ws.cell(row=r, column=1, value='Бленд Q2 (без резерва)').font = BOLD
ws.cell(row=r, column=2, value=f'=SUM({IN}!B39:B44)').number_format = MONEY
ws.cell(row=r, column=3, value=f'={KOG}!G12').number_format = NUM1
ws.cell(row=r, column=4, value='=B21/C21').number_format = MONEY
ws.cell(row=r, column=5, value=f'=D21+{IN}!$B$10').number_format = MONEY
ws.cell(row=r, column=6, value=f'=E21/($B$11*{IN}!$B$7/12)').number_format = MONTHS
ws.cell(row=r, column=7, value=f'=($B$11*{IN}!$B$7*{IN}!$B$9)/E21').number_format = NUM1
for c in range(1, 8):
    ws.cell(row=r, column=c).font = BOLD
borders(ws, 14, 21, 1, 7)

block_title(ws, 23, 'Блок 3. Текущий (Q1 факт) vs целевой (Q2 план)')
headers = ['Метрика', 'Текущий Q1', 'Целевой Q2', 'Δ', 'Лимит / цель', 'Статус']
for i, h in enumerate(headers, start=1):
    ws.cell(row=24, column=i, value=h)
style_header(ws, 24, range(1, 7))
ws.cell(row=25, column=1, value='Маркетинговый CAC (с учётом выхода пайплайна), ₽')
ws.cell(row=25, column=2, value=f'={IN}!B34/({IN}!G34+{SMETA}!E11)').number_format = MONEY
ws.cell(row=25, column=3, value='=D21').number_format = MONEY
ws.cell(row=25, column=4, value='=C25-B25').number_format = MONEY
ws.cell(row=26, column=1, value='Полный CAC (+ стоимость продаж), ₽')
ws.cell(row=26, column=2, value=f'=B25+{IN}!$B$10').number_format = MONEY
ws.cell(row=26, column=3, value='=E21').number_format = MONEY
ws.cell(row=26, column=4, value='=C26-B26').number_format = MONEY
ws.cell(row=27, column=1, value='CAC payback, мес (по среднему ACV когорты)')
ws.cell(row=27, column=2, value=f'=B26/($B$10*{IN}!$B$7/12)').number_format = MONTHS
ws.cell(row=27, column=3, value='=F21').number_format = MONTHS
ws.cell(row=27, column=4, value='=C27-B27').number_format = MONTHS
ws.cell(row=27, column=5, value='≤ 12 мес')
ws.cell(row=27, column=6, value='=IF(C27<=12,"✓ в лимите","✗ превышение")')
ws.cell(row=28, column=1, value='LTV/CAC (LTV — верхняя граница 1/churn)')
ws.cell(row=28, column=2, value=f'=($B$10*{IN}!$B$7*{IN}!$B$9)/B26').number_format = NUM1
ws.cell(row=28, column=3, value='=G21').number_format = NUM1
ws.cell(row=28, column=4, value='=C28-B28').number_format = NUM1
ws.cell(row=28, column=5, value='≥ 3')
ws.cell(row=28, column=6, value='=IF(C28>=3,"✓ здоровая экономика","✗ ниже нормы")')
ws.cell(row=29, column=1, value='LTV/CAC (LTV основной, ДЗ 3: горизонт 3 года)')
ws.cell(row=29, column=2, value=f'=($B$10*{IN}!$B$7*$B$6)/B26').number_format = NUM1
ws.cell(row=29, column=3, value=f'=($B$11*{IN}!$B$7*$B$6)/C26').number_format = NUM1
ws.cell(row=29, column=4, value='=C29-B29').number_format = NUM1
ws.cell(row=29, column=5, value='≥ 3')
ws.cell(row=29, column=6, value='=IF(C29>=3,"✓ здоровая экономика","✗ ниже нормы")')
borders(ws, 24, 29, 1, 6)
ws['A31'] = ('Оговорки (по проверке 3): (1) payback и LTV/CAC считаются по ACV самого канала / среднему ACV когорты — '
             'для конференции (чек 2,5 млн ₽) payback ~5 мес, а не 8,3 при стандартном ACV; (2) методика payback Q1 '
             'отличается от ДЗ 3 (план 7,2 мес) и проверки 2 (~6,3 мес): здесь CAC включает стоимость продаж и кредит '
             'за выход пайплайна — при сборке итогового GTM-документа зафиксировать одну методику; (3) email ⚠️ — '
             'сделки реактивации плохо атрибутируются, CAC условный, измерять через прирост CR когорт (решение из 02).')
ws['A31'].alignment = WRAP
for col, w in zip('ABCDEFG', [46, 16, 12, 20, 16, 16, 12]):
    ws.column_dimensions[col].width = w

# ================================================================ Лист 6: Рычаги
ws = wb.create_sheet('Рычаги')
ws['A1'] = 'За счёт каких рычагов достигается цель'
ws['A1'].font = TITLE

headers = ['Код', 'Рычаг', 'Механика (наблюдение → изменение)', 'Целевой эффект (модель)', 'Риск']
for i, h in enumerate(headers, start=1):
    ws.cell(row=3, column=i, value=h)
style_header(ws, 3, range(1, 6))

levers = [
    ('Г1', 'Двойная квалификация вебинарных MQL',
     'Часть MQL нецелевая (кейс) → регистрация ≠ MQL, квалификация до передачи в продажи; '
     'стоимость целевого SQL растёт ×1,4 (ссылка «Входные данные»!B16), поток падает, качество растёт',
     f'="SQL вебинаров Q2: "&TEXT({KOG}!F6,"#,##0.0")&" при бюджете "&TEXT({KOG}!B6/1000000,"0.0")&" млн ₽; цель CR целевых MQL→SQL ≥ 18% (база 12% — бленд, не целевых)"',
     'низкий'),
    ('Г2', 'Перераспределение в контент (+1,4 млн ₽)',
     'Лучшая экономика факта Q1: SQL за 28,5 тыс ₽ против бленда 72,4 тыс → усиление канала; '
     'оговорка: линейное масштабирование — верхняя оценка (лаг 3–6 мес, предельная отдача)',
     f'="SQL контента Q2: "&TEXT({KOG}!F7,"#,##0.0")&"; бленд стоимость SQL плана Q2: "&TEXT(SUM({IN}!B39:B44)/{KOG}!F12/1000,"#,##0.0")&" тыс ₽ против 72,4 тыс в Q1"',
     'низкий'),
    ('Г3', 'Email-нуртуринг под Q4-бюджетирование',
     '+2 п.п. к CR прогреваемых когорт → +5 SQL/кв (допущение, «Входные данные»!B18); '
     'атрибуция через прирост CR когорт; возможно частичное пересечение с MQL контента/вебинаров',
     f'="+"&TEXT({KOG}!G10,"0.0")&" сделки, +"&TEXT({KOG}!H10/1000000,"0.0")&" млн ₽ ARR в Q3–Q4"',
     'низкий'),
    ('Г4', 'Конференция: формат «доклад + ROI», отбор по составу',
     'CPL ×3,1 от плана при лучшем CR→SQL 55% и высоком чеке → не отключать, менять формат; '
     'коэф. стоимости SQL ×0,6 («Входные данные»!B17) — допущение без прямой опоры в данных',
     f'="SQL конференции: "&TEXT({KOG}!F8,"#,##0.0")&" против 13,2 при старом CPL; сделки: "&TEXT({KOG}!G8,"#,##0.0")&", ARR "&TEXT({KOG}!H8/1000000,"0.0")&" млн ₽"',
     'низкий (числовая цель — допущение)'),
    ('Г5', 'ABM: пилот, без роста бюджета',
     '4 крупные сделки в пайплайне не подтверждены → не масштабировать до выхода; '
     'upside 1 сделка × 2,5 млн ₽ в базовый прогноз не включён',
     f'="upside: +"&TEXT({IN}!B19*{IN}!B4/1000000,"0.0")&" млн ₽ ARR сверх прогноза (справочно)"',
     'высокий'),
    ('—', 'Структурный: выход пайплайна Q1',
     '45 потенциальных сделок Q1 × p 20% → 9,0 сделок без новых маркетинговых затрат; '
     '60% закрытых сделок Q1 пришли от лидов прошлых периодов — вклад квартала откладывается',
     f'="+"&TEXT({SMETA}!E11,"#,##0.0")&" сделок, "&TEXT({SMETA}!F11/1000000,"0.0")&" млн ₽ ARR в Q2–Q3"',
     'низкий (данные Q1)'),
]
for i, row in enumerate(levers):
    r = 4 + i
    for c, v in enumerate(row, start=1):
        ws.cell(row=r, column=c, value=v).alignment = WRAP
borders(ws, 3, 4 + len(levers) - 1, 1, 5)

r = 11
block_title(ws, r, 'Итог')
summary = [
    f'="Прогноз нового ARR (известные источники): "&TEXT({MOST}!B19/1000000,"#,##0.0")&" млн ₽"',
    f'="Цель А (+72 млн): "&IF({MOST}!B19>=72000000,"✓ выполняется с запасом "&TEXT(({MOST}!B19-72000000)/1000000,"#,##0.0")&" млн ₽ — статус держится на допущениях (см. «Мост ARR»)","✗ не достигается")',
    f'="Цель Б (+180 млн): "&IF({MOST}!B19>=180000000,"✓","✗ только с когортами Q3–Q4 — прогноз является нижней границей, план есть только на Q2")',
    f'="SQL за H1: "&TEXT({IN}!E34+{KOG}!F12,"#,##0")&" = "&TEXT(({IN}!E34+{KOG}!F12)/{IN}!B14,"0%")&" годового плана ДЗ 3 ("&TEXT({IN}!B14,"#,##0")&" SQL) за полгода — темп выше цели +25%"',
    '="Экономика: payback "&TEXT(Экономика!B27,"0.0")&" → "&TEXT(Экономика!C27,"0.0")&" мес (лимит 12); LTV/CAC по ДЗ 3 (3 года): "&TEXT(Экономика!B29,"0.0")&" → "&TEXT(Экономика!C29,"0.0")',
]
for i, f in enumerate(summary):
    ws.cell(row=r + 1 + i, column=1, value=f)
for rr in range(r + 1, r + 1 + len(summary)):
    ws.cell(row=rr, column=1).alignment = WRAP

for col, w in zip('ABCDE', [6, 30, 52, 52, 22]):
    ws.column_dimensions[col].width = w

out = 'дз 5/03_Прогноз_ARR_и_экономика.xlsx'
wb.save(out)
print('Сохранено:', out)

# ---------------------------------------------------------------- контрольный пересчёт
p = 0.20
acv_big, acv_std = 2_500_000, 1_500_000
pipe = {'Директ': 8, 'Вебинары': 11, 'Контент': 9, 'Конференция': 6, 'ABM': 4, 'Email': 7}
pipe_deals = {k: v * p for k, v in pipe.items()}
pipe_arr = {k: d * (acv_big if k in ('Конференция', 'ABM') else acv_std) for k, d in pipe_deals.items()}
print('\nСмета пайплайна: сделки =', round(sum(pipe_deals.values()), 1),
      'ARR =', round(sum(pipe_arr.values()) / 1e6, 1), 'млн',
      '| Q2 =', round(sum(pipe_arr.values()) * 0.6 / 1e6, 1), 'Q3 =', round(sum(pipe_arr.values()) * 0.4 / 1e6, 1))

st_sql = {'Директ': 3200000 / (210 * .34), 'Вебинары': 4500000 / (620 * .12),
          'Контент': 2100000 / (180 * .41), 'Конференция': 5000000 / (40 * .55)}
plan = {'Директ': 2_500_000, 'Вебинары': 3_800_000, 'Контент': 3_500_000, 'Конференция': 3_000_000}
koef = {'Директ': 1, 'Вебинары': 1.4, 'Контент': 1, 'Конференция': 0.6}
sql_q2 = {k: plan[k] / (st_sql[k] * koef[k]) for k in plan}
sql_q2['Email'] = 5
deals_q2 = {k: v * p for k, v in sql_q2.items()}
deals_q2['ABM'] = 0
arr_q2 = {k: d * (acv_big if k in ('Конференция', 'ABM') else acv_std) for k, d in deals_q2.items()}
print('Когорта Q2: SQL =', round(sum(sql_q2.values()), 1), 'сделки =', round(sum(deals_q2.values()), 1),
      'ARR =', round(sum(arr_q2.values()) / 1e6, 1), 'млн',
      '| Q3 =', round(sum(arr_q2.values()) * 0.7 / 1e6, 1), 'Q4 =', round(sum(arr_q2.values()) * 0.3 / 1e6, 1))

q1_arr = 4*1.5 + 1*1.5 + 3*1.5 + 2*2.5 + 1*2.5 + 3*1.5
bridge = q1_arr + sum(pipe_arr.values())/1e6 + sum(arr_q2.values())/1e6
print('Мост ARR: Q1 =', q1_arr, 'млн; итого =', round(bridge, 1), 'млн')

avg_q1 = (q1_arr*1e6 + sum(pipe_arr.values())) / (14 + 9.0)
avg_q2 = sum(arr_q2.values()) / sum(deals_q2.values())
mgm_q1, mgm_q2 = avg_q1 * .8 / 12, avg_q2 * .8 / 12
cac_q1 = 17_500_000 / (14 + 9.0) + 150_000
cac_q2 = 15_500_000 / sum(deals_q2.values()) + 150_000
ltv_top_q1, ltv_top_q2 = avg_q1 * .8 / .15, avg_q2 * .8 / .15
ltv_dz3_q1, ltv_dz3_q2 = avg_q1 * .8 * 3, avg_q2 * .8 * 3
print('Средний ACV: Q1 =', round(avg_q1/1e6, 2), 'млн; Q2 =', round(avg_q2/1e6, 2), 'млн')
print('Экономика: Q1 CAC =', round(cac_q1/1e3), 'тыс, payback =', round(cac_q1/mgm_q1, 1), 'мес,',
      'LTV/CAC (1/churn) =', round(ltv_top_q1/cac_q1, 1), ', (ДЗ 3) =', round(ltv_dz3_q1/cac_q1, 1))
print('           Q2 CAC =', round(cac_q2/1e3), 'тыс, payback =', round(cac_q2/mgm_q2, 1), 'мес,',
      'LTV/CAC (1/churn) =', round(ltv_top_q2/cac_q2, 1), ', (ДЗ 3) =', round(ltv_dz3_q2/cac_q2, 1))
cac_conf = 3_000_000 / (sql_q2['Конференция'] * p) + 150_000
print('Конференция: полный CAC =', round(cac_conf/1e3), 'тыс, payback =', round(cac_conf/(2.5e6*.8/12), 1),
      'мес, LTV/CAC =', round(2.5e6*.8/.15/cac_conf, 1))
h1_sql = 241.6 + sum(sql_q2.values())
print('SQL H1 =', round(h1_sql), '=', round(h1_sql / 644 * 100, 1), '% годового плана 644;',
      'бленд ст. SQL Q2 =', round(15.5e6 / sum(sql_q2.values()) / 1e3, 1), 'тыс')
