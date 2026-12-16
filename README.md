# Steel Demand Forecasting

Excel-in / Excel-out demand forecasting for steel service centres.

## Features
- Upload Excel workbook through Streamlit or CLI.
- Recognise common steel service-centre columns including SO CREATE, Order Qty., Open Qty, B P Name, DIVISION, RAW MAT GRADE, GRADE, THICKNESS and WIDTH.
- Aggregate monthly demand by customer, material, grade, thickness and width.
- Generate moving-average and weighted-moving-average forecasts.
- Report backlog, finished goods and WIP separately to avoid accidental double counting.
- Export an eight-sheet formatted Excel report.

## Run
Python 3.10+ is recommended.

```bash
python -m venv .venv
# Windows: .venv\\Scripts\\activate
# macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt
streamlit run app.py
```

Upload an `.xlsx` workbook, select worksheet/date basis/dimensions/horizon/method, and download the generated workbook.

## CLI
```bash
python -m steel_forecast.cli input.xlsx forecast_output.xlsx --horizon 3 --window 3 --method both
```

## Forecasting cautions
A one-time open-order extract is backlog, not a historical demand time series. Reliable forecasting needs repeated historical order or dispatch transactions, ideally 24–36 months. The tool keeps forecast, open backlog, FG stock and WIP separate; it does not blindly add backlog to forecast or calculate net procurement requirements. Forecast accuracy is not claimed without holdout testing against actual outcomes.

## Tests
```bash
pytest
```

The app processes workbooks locally and does not send customer data to a remote forecasting API.
