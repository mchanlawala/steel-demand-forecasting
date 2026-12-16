"""Generate a synthetic Excel input template for the Steel Demand Forecasting app.

All rows are fictional examples. Never put customer production data in this template.
"""
from datetime import date
from pathlib import Path
from openpyxl import Workbook
from openpyxl.styles import Alignment, Font, PatternFill
from openpyxl.worksheet.table import Table, TableStyleInfo

OUT = Path("input.xlsx")
headers = [
    "District", "DIVISION", "Sales Office", "B  P  CODE", "B P Name",
    "Contract_No", "SO NUMBER", "SO ITEM", "SO CREATE", "RAW MAT GRADE",
    "GRADE", "SO MATERIAL", "THICKNESS", "WIDTH", "LENGTH", "Min Wt",
    "Max Wt", "Order Qty.", "Open Qty", "FG STK", "HR rolled", "TOTAL-WIP",
    "CRM1 - WIP", "CRM2 - WIP", "Slit Ratio", "DIA", "Int Edge Cond",
    "OIL TYPE", "Customer Req date", "Committed Date",
]
rows = [
    ["Pune","CRCA","Pune","C0001","Sample Customer A","CTR-1001","450000001","10",date(2026,1,5),"JSH270C","CRCA-270","MAT-CR-001",1.0,525,0,8,12,120,45,10,5,8,3,2,98.44,508,"Trimmed","Dry",date(2026,2,10),date(2026,2,12)],
    ["Pune","CRCA","Pune","C0002","Sample Customer B","CTR-1002","450000002","10",date(2026,1,12),"JSH270C","CRCA-270","MAT-CR-001",1.0,500,0,6,10,90,30,8,4,6,2,2,93.75,508,"Mill Edge","Oiled",date(2026,2,15),date(2026,2,18)],
    ["Mumbai","HRPO","Mumbai","C0003","Sample Customer C","CTR-1003","450000003","20",date(2026,2,3),"SAE1006","HRPO-1006","MAT-HR-006",2.0,300,0,10,15,150,75,20,10,15,7,8,93.75,610,"Trimmed","Dry",date(2026,3,5),date(2026,3,8)],
    ["Pune","CRCA","Pune","C0001","Sample Customer A","CTR-1004","450000004","10",date(2026,2,18),"JSH270C","CRCA-270","MAT-CR-001",1.0,525,0,8,12,140,60,12,6,9,4,3,98.44,508,"Trimmed","Dry",date(2026,3,20),date(2026,3,22)],
    ["Chennai","CRCA","Chennai","C0004","Sample Customer D","CTR-1005","450000005","10",date(2026,3,7),"JSH270C","CRCA-270","MAT-CR-001",1.2,600,0,7,11,110,55,9,5,7,3,4,93.75,508,"Mill Edge","Oiled",date(2026,4,10),date(2026,4,12)],
    ["Mumbai","HRPO","Mumbai","C0003","Sample Customer C","CTR-1006","450000006","20",date(2026,3,21),"SAE1006","HRPO-1006","MAT-HR-006",2.0,300,0,10,15,160,80,22,12,16,8,8,93.75,610,"Trimmed","Dry",date(2026,4,15),date(2026,4,18)],
]
wb = Workbook()
ws = wb.active
ws.title = "Orders"
ws.append(headers)
for row in rows:
    ws.append(row)
ws.freeze_panes = "A2"
ws.auto_filter.ref = ws.dimensions
ws.row_dimensions[1].height = 34
for cell in ws[1]:
    cell.font = Font(bold=True, color="FFFFFF")
    cell.fill = PatternFill("solid", fgColor="17365D")
    cell.alignment = Alignment(wrap_text=True, vertical="center")
for col in ws.columns:
    letter = col[0].column_letter
    ws.column_dimensions[letter].width = min(max(max(len(str(c.value or "")) for c in col) + 2, 12), 24)
for row in ws.iter_rows(min_row=2):
    for cell in row:
        if cell.is_date:
            cell.number_format = "yyyy-mm-dd"
table = Table(displayName="SteelOrders", ref=ws.dimensions)
table.tableStyleInfo = TableStyleInfo(name="TableStyleMedium2", showRowStripes=True)
ws.add_table(table)

guide = wb.create_sheet("Read Me")
notes = [
    ["STEEL DEMAND FORECASTING — INPUT TEMPLATE"],
    ["Purpose", "Starter workbook for the Excel upload application."],
    ["Sample data", "All six order rows are synthetic examples, not real customer or production records."],
    ["Required columns", "SO CREATE and Order Qty."],
    ["Recommended dimensions", "B P Name, DIVISION, RAW MAT GRADE, GRADE, SO MATERIAL, THICKNESS, WIDTH."],
    ["Optional supply/backlog", "Open Qty, FG STK, HR rolled, TOTAL-WIP, CRM1 - WIP, CRM2 - WIP."],
    ["Dates", "SO CREATE is order creation date; Customer Req date and Committed Date are optional."],
    ["Units", "Use a consistent quantity unit, preferably metric tonnes, for order, open, stock and WIP quantities."],
    ["History", "Append historical order transactions, ideally 24–36 months, for more meaningful forecasts."],
    ["Important", "Open Qty is backlog, not historical demand. The app reports it separately and does not add it to forecast."],
    ["Data quality", "Use one row per order line/material requirement; avoid duplicates and inconsistent grade/dimension codes."],
    ["Usage", "Upload input.xlsx in Streamlit or use it as a template for your own workbook."],
]
for row in notes:
    guide.append(row)
guide.column_dimensions["A"].width = 30
guide.column_dimensions["B"].width = 115
for cell in guide[1]:
    cell.font = Font(bold=True, color="FFFFFF", size=14)
    cell.fill = PatternFill("solid", fgColor="17365D")
for r in range(2, guide.max_row + 1):
    guide.cell(r, 1).font = Font(bold=True, color="17365D")
    guide.cell(r, 2).alignment = Alignment(wrap_text=True, vertical="top")
guide.freeze_panes = "A2"
wb.save(OUT)
print(f"Created {OUT.resolve()}")
