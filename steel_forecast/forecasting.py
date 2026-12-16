"""Transparent baseline demand forecasting methods."""
from dataclasses import dataclass
import numpy as np
import pandas as pd

@dataclass(frozen=True)
class ForecastConfig:
 horizon:int=3
 window:int=3
 method:str="both"

def forecast_demand(data:pd.DataFrame,dimensions:list[str],config:ForecastConfig):
 actual=(data.assign(period=data.forecast_date.dt.to_period("M").dt.to_timestamp())
         .groupby(["period",*dimensions],dropna=False,as_index=False).demand_qty_mt.sum()
         .rename(columns={"demand_qty_mt":"actual_demand_mt"}))
 rows=[]
 if data.empty: return actual,pd.DataFrame()
 end=data.forecast_date.max().to_period("M").to_timestamp()
 groups=data.groupby(dimensions,dropna=False,sort=False) if dimensions else [((),data)]
 for key,group in groups:
  if not isinstance(key,tuple): key=(key,)
  monthly=group.set_index("forecast_date").demand_qty_mt.resample("MS").sum()
  monthly=monthly.reindex(pd.date_range(monthly.index.min(),end,freq="MS"),fill_value=0.0)
  vals=monthly.to_numpy(float)[-config.window:]
  ma=float(np.mean(vals)) if len(vals) else 0.0
  weights=np.arange(1,len(vals)+1,dtype=float)
  wma=float(np.average(vals,weights=weights)) if len(vals) else 0.0
  count=group.forecast_date.dt.to_period("M").nunique()
  chosen=ma if config.method=="moving_average" else wma
  method="MOVING_AVERAGE" if config.method=="moving_average" else "WEIGHTED_MOVING_AVERAGE"
  for i in range(1,config.horizon+1):
   row=dict(zip(dimensions,key))
   row.update({"history_start":monthly.index.min(),"history_end":monthly.index.max(),
    "months_of_history":int(count),"forecast_month":end+pd.offsets.MonthBegin(i),
    "moving_average_mt":round(ma,2),"weighted_moving_average_mt":round(wma,2),
    "forecast_qty_mt":round(max(0,chosen),2),"forecast_method":method,
    "history_status":"OK" if count>=max(3,config.window) else "Limited history"})
   rows.append(row)
 forecast=pd.DataFrame(rows)
 return actual,forecast
