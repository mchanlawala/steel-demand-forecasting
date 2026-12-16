"""Excel input preparation and forecast workbook generation."""
from datetime import datetime
from io import BytesIO
import pandas as pd
from .columns import normalise_columns,available_dimensions,display_name
from .forecasting import ForecastConfig,forecast_demand
from .report import write_report

DATE_OPTIONS={"Order creation date":"order_date","Customer requested date":"customer_req_date","Committed date":"committed_date"}
def _number(s):
 if pd.api.types.is_numeric_dtype(s): return pd.to_numeric(s,errors="coerce")
 return pd.to_numeric(s.astype(str).str.replace(",","",regex=False).str.strip(),errors="coerce")
def _date(s):
 if pd.api.types.is_numeric_dtype(s) and s.dropna().median()>20000:
  return pd.to_datetime(s,unit="D",origin="1899-12-30",errors="coerce")
 return pd.to_datetime(s,errors="coerce",dayfirst=False)
def create_forecast_workbook(source,date_field="order_date",quantity_field="order_qty",dimensions=None,config=None,source_name="input.xlsx",sheet_name="Sheet1"):
 config=config or ForecastConfig()
 frame=normalise_columns(source)
 dimensions=dimensions or available_dimensions(frame)
 if date_field not in frame: raise ValueError(f"Date field '{date_field}' not found.")
 if quantity_field not in frame: raise ValueError(f"Quantity field '{quantity_field}' not found.")
 work=frame.copy()
 work["forecast_date"]=_date(work[date_field]); work["demand_qty_mt"]=_number(work[quantity_field])
 invalid_dates=int(work.forecast_date.isna().sum()); invalid_qty=int(work.demand_qty_mt.isna().sum())
 negative=int((work.demand_qty_mt.fillna(0)<0).sum())
 clean=work[work.forecast_date.notna() & work.demand_qty_mt.notna() & (work.demand_qty_mt>=0)].copy()
 for col in dimensions: clean[col]=clean[col].fillna("(Blank)")
 if clean.empty: raise ValueError("No valid dated, non-negative demand rows found.")
 actuals,forecast=forecast_demand(clean,dimensions,config)
 if forecast.empty: raise ValueError("No forecast rows could be generated.")
 backlog=pd.DataFrame()
 if "open_qty" in frame:
  backlog=frame.copy(); backlog["Open Qty (MT)"]=_number(backlog.open_qty)
  backlog=backlog[backlog["Open Qty (MT)"].fillna(0)>0]
 supply_cols=[c for c in ["fg_stock","total_wip","hr_rolled","crm1_wip","crm2_wip"] if c in frame]
 supply=frame[[*dimensions,*supply_cols]].copy() if supply_cols else pd.DataFrame()
 summary=forecast.groupby("forecast_month",as_index=False).forecast_qty_mt.sum().rename(columns={"forecast_month":"Forecast Month","forecast_qty_mt":"Forecast Demand (MT)"})
 actuals=actuals.rename(columns={"period":"Month","actual_demand_mt":"Actual Demand (MT)",**{c:display_name(c) for c in dimensions}})
 forecast=forecast.rename(columns={**{c:display_name(c) for c in dimensions},
  "history_start":"History Start","history_end":"History End","months_of_history":"Months of History",
  "forecast_month":"Forecast Month","moving_average_mt":"Moving Average (MT)",
  "weighted_moving_average_mt":"Weighted Moving Average (MT)","forecast_qty_mt":"Forecast Quantity (MT)",
  "forecast_method":"Forecast Method","history_status":"History Status"})
 warnings=[]
 months=clean.forecast_date.dt.to_period("M").nunique()
 if months<12: warnings.append("Less than 12 months of history: annual seasonality cannot be assessed.")
 warnings += ["Open Qty is backlog and is reported separately, not added to historical demand.",
  "Forecast and backlog must not be added without a clear order cut-off rule.",
  "FG stock/WIP are source-line details. Validate repeated stock values before summing.",
  "No forecast accuracy is claimed; use historical holdout periods to validate."]
 quality=pd.DataFrame([
  ("Source file",source_name),("Worksheet",sheet_name),("Input rows",len(frame)),
  ("Forecastable rows",len(clean)),("Invalid dates",invalid_dates),("Invalid quantities",invalid_qty),
  ("Negative quantities excluded",negative),("History start",clean.forecast_date.min()),
  ("History end",clean.forecast_date.max()),("Months of history",months),
  ("Forecast series",len(forecast)//config.horizon),("Forecast horizon",config.horizon),
  ("Method",config.method),("Generated at",datetime.now().astimezone().isoformat()),
 ],columns=["Check","Value"])
 methodology=pd.DataFrame([
  ("Moving average",f"Mean of latest {config.window} monthly observations."),
  ("Weighted moving average",f"Weights 1 to {config.window}; latest month gets highest weight."),
  ("Missing months","Missing months between first and last transaction for each series are filled with zero."),
  ("Horizon","The baseline repeats the latest calculated level; it does not model trend or seasonality."),
  ("Open demand","Shown separately; not added to forecast."),
  ("Accuracy","Not calculated without holdout actuals."),
 ],columns=["Item","Explanation"])
 return write_report(summary=summary,forecast=forecast,actuals=actuals,backlog=backlog,supply=supply,quality=quality,warnings=pd.DataFrame({"Warning":warnings}),methodology=methodology)
