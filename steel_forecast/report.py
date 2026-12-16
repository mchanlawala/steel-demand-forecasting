"""Formatted multi-sheet Excel report writer."""
from io import BytesIO
import pandas as pd
from openpyxl import load_workbook
from openpyxl.styles import Font,PatternFill,Alignment
from openpyxl.chart import BarChart,Reference
from openpyxl.utils import get_column_letter

def write_report(*,summary,forecast,actuals,backlog,supply,quality,warnings,methodology):
 sheets={"Forecast Summary":summary,"Forecast Detail":forecast,"Monthly Actuals":actuals,
 "Open Demand":backlog,"Supply Snapshot":supply,"Data Quality":quality,"Warnings":warnings,"Methodology":methodology}
 stream=BytesIO()
 with pd.ExcelWriter(stream,engine="openpyxl") as writer:
  for name,df in sheets.items():
   df.to_excel(writer,sheet_name=name,index=False)
 stream.seek(0); wb=load_workbook(stream)
 for ws in wb.worksheets:
  ws.freeze_panes="A2"; ws.sheet_view.showGridLines=False
  if ws.max_row:
   for cell in ws[1]:
    cell.font=Font(bold=True,color="FFFFFF"); cell.fill=PatternFill("solid",fgColor="17365D")
    cell.alignment=Alignment(wrap_text=True,vertical="center")
   ws.row_dimensions[1].height=28
  for col in ws.columns:
   letter=get_column_letter(col[0].column)
   ws.column_dimensions[letter].width=min(max(max(len(str(c.value or "")) for c in col[:300])+2,12),38)
  if ws.max_row>1 and ws.max_column>0: ws.auto_filter.ref=ws.dimensions
 ws=wb["Forecast Summary"]
 if ws.max_row>1 and ws.max_column>1:
  chart=BarChart(); chart.type="col"; chart.title="Forecast Demand by Month"; chart.y_axis.title="MT"
  chart.add_data(Reference(ws,min_col=2,min_row=1,max_row=ws.max_row),titles_from_data=True)
  chart.set_categories(Reference(ws,min_col=1,min_row=2,max_row=ws.max_row)); ws.add_chart(chart,"D2")
 out=BytesIO(); wb.save(out); return out.getvalue()
