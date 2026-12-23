from pathlib import Path

import pandas as pd
import plotly.express as px
import streamlit as st

from src.pipeline import BASE_DIR, run_pipeline
from src.validation import validate_sales_data


st.set_page_config(
    page_title="Personal Finance Tracker",
    page_icon="💰",
    layout="wide",
)

DATA_PATH = BASE_DIR / "data" / "historical_sales.csv"
METRICS_PATH = BASE_DIR / "reports" / "runtime_metrics.json"


@st.cache_data
def load_data(path, modified_time):
    data = pd.read_csv(path, parse_dates=["date"])
    validate_sales_data(data)
    return data


st.title("💰 Personal Finance Tracker")
st.caption("Interactive historical sales analysis")

if not DATA_PATH.exists() or not METRICS_PATH.exists():
    with st.spinner("Preparing your 80,000 transaction dataset..."):
        run_pipeline()
    st.cache_data.clear()

if st.button("Regenerate 80,000 records"):
    with st.spinner("Generating fresh transaction data..."):
        run_pipeline()
    st.cache_data.clear()
    st.rerun()

try:
    data = load_data(str(DATA_PATH), DATA_PATH.stat().st_mtime)
    metrics = pd.read_json(METRICS_PATH, typ="series")

except (OSError, ValueError, KeyError) as error:
    st.error(f"Unable to load dashboard data: {error}")
    st.stop()

st.sidebar.header("Filters")

categories = st.sidebar.multiselect(
    "Category",
    sorted(data["category"].unique()),
    default=sorted(data["category"].unique()),
)

regions = st.sidebar.multiselect(
    "Region",
    sorted(data["region"].unique()),
    default=sorted(data["region"].unique()),
)

minimum_date = data["date"].min().date()
maximum_date = data["date"].max().date()

date_range = st.sidebar.date_input(
    "Transaction date range",
    value=(minimum_date, maximum_date),
    min_value=minimum_date,
    max_value=maximum_date,
)

if isinstance(date_range, tuple) and len(date_range) == 2:
    start_date, end_date = date_range
else:
    start_date, end_date = minimum_date, maximum_date

filtered = data[
    data["category"].isin(categories)
    & data["region"].isin(regions)
    & data["date"].between(
        pd.Timestamp(start_date),
        pd.Timestamp(end_date) + pd.Timedelta(days=1) - pd.Timedelta(seconds=1),
    )
].copy()

total_sales = filtered["amount"].sum()
average_sale = filtered["amount"].mean() if not filtered.empty else 0
transaction_count = len(filtered)

col1, col2, col3 = st.columns(3)
col1.metric("Total Sales", f"₹{total_sales:,.2f}")
col2.metric("Average Transaction", f"₹{average_sale:,.2f}")
col3.metric("Transactions", f"{transaction_count:,}")

st.divider()

if filtered.empty:
    st.warning("No transactions match the selected filters.")
    st.stop()

st.subheader("Historical Sales Trend")

daily_sales = (
    filtered.groupby("date", as_index=False)["amount"]
    .sum()
    .sort_values("date")
)

fig_trend = px.line(
    daily_sales,
    x="date",
    y="amount",
    title="Sales over time",
    markers=True,
    labels={"date": "Date", "amount": "Sales (₹)"},
)
st.plotly_chart(fig_trend, use_container_width=True)

left, right = st.columns(2)

with left:
    st.subheader("Sales by Category")
    category_sales = (
        filtered.groupby("category", as_index=False)["amount"]
        .sum()
        .sort_values("amount", ascending=False)
    )
    fig_category = px.bar(
        category_sales,
        x="category",
        y="amount",
        color="category",
        labels={"amount": "Sales (₹)", "category": "Category"},
    )
    st.plotly_chart(fig_category, use_container_width=True)

with right:
    st.subheader("Sales by Region")
    region_sales = filtered.groupby("region", as_index=False)["amount"].sum()
    fig_region = px.pie(
        region_sales,
        names="region",
        values="amount",
        hole=0.4,
    )
    st.plotly_chart(fig_region, use_container_width=True)

st.subheader("Payment Method Analysis")
payment_sales = (
    filtered.groupby("payment_method", as_index=False)["amount"]
    .sum()
)
fig_payment = px.bar(
    payment_sales,
    x="payment_method",
    y="amount",
    color="payment_method",
    labels={"amount": "Sales (₹)", "payment_method": "Payment Method"},
)
st.plotly_chart(fig_payment, use_container_width=True)

st.subheader("Transaction Records")
st.dataframe(filtered, use_container_width=True, hide_index=True)

st.download_button(
    "Download filtered transactions",
    data=filtered.to_csv(index=False).encode("utf-8"),
    file_name="filtered_sales.csv",
    mime="text/csv",
)

st.divider()
st.subheader("Performance")

st.write(f"**Dataset size:** {len(data):,} records")
st.write(f"**Generation and processing time:** {metrics['runtime_seconds']:.4f} seconds")
st.write("Runtime is measured during data generation, validation and CSV export.")
