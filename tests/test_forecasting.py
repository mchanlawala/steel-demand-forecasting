import pandas as pd
from steel_forecast.forecasting import ForecastConfig,forecast_demand

def test_forecast_horizon_and_methods():
 df=pd.DataFrame({"forecast_date":pd.to_datetime(["2025-01-03","2025-02-03","2025-03-03"]),"demand_qty_mt":[100.,200.,300.],"customer":["A"]*3})
 actual,fc=forecast_demand(df,["customer"],ForecastConfig(horizon=2,window=3,method="both"))
 assert len(fc)==2 and len(actual)==3
 assert fc.iloc[0].moving_average_mt==200
 assert round(fc.iloc[0].weighted_moving_average_mt,2)==233.33

def test_zero_fill_gap():
 df=pd.DataFrame({"forecast_date":pd.to_datetime(["2025-01-03","2025-03-03"]),"demand_qty_mt":[100.,300.],"customer":["A","A"]})
 _,fc=forecast_demand(df,["customer"],ForecastConfig(horizon=1,window=3,method="moving_average"))
 assert fc.iloc[0].moving_average_mt==133.33
