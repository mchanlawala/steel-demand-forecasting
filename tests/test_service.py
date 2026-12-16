from io import BytesIO
import pandas as pd
from openpyxl import load_workbook
from steel_forecast.service import create_forecast_workbook
from steel_forecast.forecasting import ForecastConfig

def test_report_sheets():
 df=pd.DataFrame({"SO CREATE":pd.to_datetime(["2025-01-03","2025-02-03","2025-03-03"]),"B P Name":["Customer A"]*3,"Order Qty.":[100,110,120],"Open Qty":[20,10,0],"FG STK":[4,4,4]})
 payload=create_forecast_workbook(df,dimensions=["customer"],config=ForecastConfig(2,3,"both"))
 wb=load_workbook(BytesIO(payload))
 assert wb.sheetnames==["Forecast Summary","Forecast Detail","Monthly Actuals","Open Demand","Supply Snapshot","Data Quality","Warnings","Methodology"]
 assert wb["Forecast Summary"].max_row==3
