from __future__ import annotations
import argparse
from pathlib import Path
import pandas as pd
from .service import create_forecast_workbook
from .forecasting import ForecastConfig

def main():
 p=argparse.ArgumentParser(description="Create steel demand forecast Excel workbook.")
 p.add_argument("input"); p.add_argument("output")
 p.add_argument("--sheet",default="0"); p.add_argument("--date-field",default="order_date",choices=["order_date","customer_req_date","committed_date"])
 p.add_argument("--horizon",type=int,default=3); p.add_argument("--window",type=int,default=3)
 p.add_argument("--method",choices=["moving_average","weighted_moving_average","both"],default="both")
 a=p.parse_args()
 if not Path(a.input).exists(): p.error(f"Input file not found: {a.input}")
 sheet=int(a.sheet) if a.sheet.isdigit() else a.sheet
 book=pd.ExcelFile(a.input); sheet_name=book.sheet_names[sheet] if isinstance(sheet,int) else sheet
 df=pd.read_excel(book,sheet_name=sheet_name)
 payload=create_forecast_workbook(df,date_field=a.date_field,config=ForecastConfig(a.horizon,a.window,a.method),source_name=Path(a.input).name,sheet_name=sheet_name)
 Path(a.output).write_bytes(payload); print(f"Created {a.output}")
if __name__=="__main__": main()
