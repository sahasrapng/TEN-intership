
import json
from pathlib import Path

import pandas as pd
import plotly.express as px
import streamlit as st

from src.validation import validate_sales
from src.analysis import analyze_sales


st.set_page_config(
    page_title="Job Board Sales Analytics",
    page_icon="📊",
    layout="wide"
)

st.title("Job Board Platform")
st.subheader("Historical Sales Analytics")

data_path = Path("data/job_sales.csv")

if not data_path.exists():
    st.error("Dataset not found. Run python main.py first.")
    st.stop()

try:
    df = pd.read_csv(data_path, parse_dates=["sale_date"])
    validate_sales(df)
    results = analyze_sales(df)
except (ValueError, OSError, KeyError) as error:
    st.error(f"Unable to load sales data: {error}")
    st.stop()

st.sidebar.header("Dashboard Filters")

categories = st.sidebar.multiselect(
    "Job Categories",
    sorted(df["job_category"].unique()),
    default=sorted(df["job_category"].unique())
)

locations = st.sidebar.multiselect(
    "Locations",
    sorted(df["location"].unique()),
    default=sorted(df["location"].unique())
)

filtered = df[
    df["job_category"].isin(categories)
    & df["location"].isin(locations)
].copy()

if filtered.empty:
    st.warning("No records match the selected filters.")
    st.stop()

filtered_results = analyze_sales(filtered)

col1, col2, col3, col4 = st.columns(4)

col1.metric("Total Revenue", f"₹{filtered_results['total_revenue']:,.0f}")
col2.metric("Applications", f"{filtered_results['total_applications']:,}")
col3.metric("Successful Hires", f"{filtered_results['total_hires']:,}")
col4.metric("Average Fee", f"₹{filtered_results['average_fee']:,.2f}")

monthly = (
    filtered.assign(month=filtered["sale_date"].dt.to_period("M").astype(str))
    .groupby("month", as_index=False)["revenue"]
    .sum()
    .sort_values("month")
)

st.subheader("Monthly Revenue")
st.plotly_chart(
    px.line(
        monthly,
        x="month",
        y="revenue",
        markers=True,
        title="Historical Monthly Revenue"
    ),
    use_container_width=True
)

left, right = st.columns(2)

with left:
    category_data = (
        filtered.groupby("job_category", as_index=False)["revenue"]
        .sum()
        .sort_values("revenue", ascending=False)
    )
    st.plotly_chart(
        px.bar(
            category_data,
            x="job_category",
            y="revenue",
            title="Revenue by Job Category"
        ),
        use_container_width=True
    )

with right:
    location_data = (
        filtered.groupby("location", as_index=False)["revenue"]
        .sum()
        .sort_values("revenue", ascending=False)
    )
    st.plotly_chart(
        px.bar(
            location_data,
            x="location",
            y="revenue",
            title="Revenue by Location"
        ),
        use_container_width=True
    )

channel_data = (
    filtered.groupby("recruitment_channel", as_index=False)["revenue"]
    .sum()
)

st.subheader("Recruitment Channel Performance")
st.plotly_chart(
    px.pie(
        channel_data,
        names="recruitment_channel",
        values="revenue",
        hole=0.4
    ),
    use_container_width=True
)

st.subheader("Booking Records")
st.dataframe(filtered.head(1000), use_container_width=True)

performance_path = Path("reports/performance.json")

if performance_path.exists():
    performance = json.loads(
        performance_path.read_text(encoding="utf-8")
    )
    st.caption(
        f"Benchmark: {performance['records_processed']:,} records | "
        f"Execution: {performance['execution_time_seconds']} seconds | "
        f"Peak memory: {performance['peak_memory_mb']} MB"
    )
