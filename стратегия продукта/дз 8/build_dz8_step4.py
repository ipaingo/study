# Шаг 4 ДЗ 8: профиль портфеля в 3 разрезах (доли считаются формулами от листа «Портфель v1»)
from openpyxl import load_workbook
from openpyxl.styles import Font, PatternFill

path = "/Users/szime/git/study/стратегия продукта/дз 8/Расчеты_ДЗ8.xlsx"
wb = load_workbook(path)
if "Профиль портфеля" in wb.sheetnames:
    del wb["Профиль портфеля"]
ws = wb.create_sheet("Профиль портфеля")
bold = Font(bold=True)
hdr = PatternFill("solid", fgColor="DDEBF7")
P = "'Портфель v1'"

ws.append(["Разрез 1. Роли инициатив", "Инициативы", "Транш, млн руб.", "Доля первого транша", "Доля со сценарием А (115)"])
roles = [
    ("Обязательные работы", "7 + 1", f"={P}!C2+{P}!C3"),
    ("Текущий бизнес", "8", f"={P}!C5"),
    ("Рост", "3", f"={P}!C4"),
    ("Платформа", "нет (инициатива 2 отложена)", 0),
    ("Исследования будущего", "6 (пилот)", f"={P}!C6"),
]
r = 2
for name, inits, formula in roles:
    ws.append([name, inits, formula, f"=C{r}/{P}!$C$10", f"=C{r}/{P}!$C$14"])
    ws[f"D{r}"].number_format = "0%"
    ws[f"E{r}"].number_format = "0%"
    r += 1
ws.append(["ИТОГО", "", f"={P}!C10", f"=SUM(D2:D6)", f"=SUM(E2:E6)"])
ws["D7"].number_format = "0%"
ws["E7"].number_format = "0%"

ws.append([])
ws.append(["Разрез 2. Горизонт первого доказательства", "Инициативы", "Транш, млн руб.", "Доля первого транша"])
ws.append(["До 3 мес. включительно", "8 (3 мес.), 6 (3 мес.)", f"={P}!C5+{P}!C6", f"=C10/{P}!$C$10"])
ws.append(["4-6 мес.", "1 (4), 7 (5), 3 (5)", f"={P}!C2+{P}!C3+{P}!C4", f"=C11/{P}!$C$10"])
ws.append(["7-12 мес.", "нет", 0, 0])
ws.append(["Более 12 мес.", "нет (все длинные ставки отложены)", 0, 0])
for rr in (10, 11):
    ws[f"D{rr}"].number_format = "0%"

ws.append([])
ws.append(["Разрез 3. Уровень неопределенности", "Инициативы", "Транш, млн руб.", "Доля первого транша"])
ws.append(["Низкая-средняя", "7", f"={P}!C2", f"=C15/{P}!$C$10"])
ws.append(["Средняя", "1, 3, 8", f"={P}!C3+{P}!C4+{P}!C5", f"=C16/{P}!$C$10"])
ws.append(["Высокая", "6", f"={P}!C6", f"=C17/{P}!$C$10"])
ws.append(["Очень высокая", "нет (инициатива 5 отложена)", 0, 0])
for rr in (15, 16, 17):
    ws[f"D{rr}"].number_format = "0%"

for row in (1, 9, 14):
    for c in ws[row]:
        c.font = bold
        c.fill = hdr
for c in ws[7]:
    c.font = bold
ws["A20"] = "Число ставок по ролям: обязательные 2, текущий бизнес 1, рост 1, платформа 0, опционы 1 (плюс 1 условный кандидат на резерв)."
ws["A21"] = "100% новой выручки портфеля дает одна ставка (инициатива 3) - осознанная концентрация, продиктованная мандатом; требует триггеров защиты (шаг 5)."
ws.column_dimensions["A"].width = 40
ws.column_dimensions["B"].width = 34
ws.column_dimensions["C"].width = 16
ws.column_dimensions["D"].width = 20
ws.column_dimensions["E"].width = 26

wb.save(path)
print("ok")
