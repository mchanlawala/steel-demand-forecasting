from __future__ import annotations
import pandas as pd
import streamlit as st
from steel_forecast.columns import normalise_columns, available_dimensions, display_name
from steel_forecast.service import create_forecast_workbook
from steel_forecast.forecasting import ForecastConfig

st.set_page_config(page_title="Steel Demand Forecasting", page_icon="🏭", layout="wide")
st.title("Steel Service Centre — Demand Forecasting")
st.caption("Upload historical order data and download a multi-sheet Excel forecast.")
uploaded = st.file_uploader("Upload Excel workbook", type=["xlsx", "xlsm"])
if uploaded is None:
    st.info("The default mapping supports Book2 fields such as SO CREATE, Order Qty., Open Qty, B P Name, RAW MAT GRADE, GRADE, THICKNESS and WIDTH.")
    st.stop()
try:
    book = pd.ExcelFile(uploaded)
    sheet = st.selectbox("Worksheet", book.sheet_names)
    raw = pd.read_excel(book, sheet_name=sheet)
    frame = normalise_columns(raw)
except Exception as exc:
    st.error(f"Unable to read workbook: {exc}")
    st.stop()
st.write(f"Loaded {len(frame):,} rows.")
date_options = {"Order creation date": "order_date", "Customer requested date": "customer_req_date", "Committed date": "committed_date"}
valid_dates = {label: col for label, col in date_options.items() if col in frame.columns}
if not valid_dates:
    st.error("No recognised date column found.")
    st.stop()
if "order_qty" not in frame.columns:
    st.error("Order Qty. column is required for booked-demand forecasting.")
    st.stop()
c1,c2,c3 = st.columns(3)
with c1:
    date_label = st.selectbox("Date basis", list(valid_dates))
with c2:
    horizon = st.number_input("Forecast horizon (months)", 1, 12, 3)
with c3:
    window = st.number_input("Moving-average window", 1, 12, 3)
defaults = [c for c in ["customer","division","raw_material_grade","finished_grade","thickness","width"] if c in frame.columns]
dims = st.multiselect("Forecast dimensions", available_dimensions(frame), default=defaults, format_func=display_name)
method_label = st.selectbox("Forecast method", ["Both (weighted average primary)", "Moving average", "Weighted moving average"])
method = {"Both (weighted average primary)":"both","Moving average":"moving_average","Weighted moving average":"weighted_moving_average"}[method_label]
st.warning("Open Qty is backlog, not historical demand. It is reported separately and is not added to the forecast. Reliable forecasting needs repeated historical order/dispatch history, ideally 24–36 months.")
if st.button("Generate forecast Excel", type="primary"):
    try:
        result = create_forecast_workbook(raw, date_field=valid_dates[date_label], dimensions=dims,
            config=ForecastConfig(horizon=int(horizon), window=int(window), method=method),
            source_name=uploaded.name, sheet_name=sheet)
        st.success("Forecast workbook generated.")
        st.download_button("Download forecast workbook", result,
            file_name=f"{uploaded.name.rsplit('.',1)[0]}_demand_forecast.xlsx",
            mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet")
    except Exception as exc:
        st.error(f"Forecast failed: {exc}")
