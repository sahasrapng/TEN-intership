import streamlit as st
import pandas as pd
import plotly.express as px
import time
from pathlib import Path

from config import load_config, validate_data
from data_generator import generate_data


st.set_page_config(
    page_title="Hospital Analytics",
    page_icon="🏥",
    layout="wide"
)

start_time = time.perf_counter()

BASE_DIR = Path(__file__).parent
DATA_PATH = BASE_DIR / "data" / "hospital_sales.csv"

st.title("🏥 Hospital Sales Analytics Dashboard")
st.caption("Historical revenue and appointment analysis")

config = load_config()

@st.cache_data
def load_dataset(path):
    return pd.read_csv(path)


try:
    if not DATA_PATH.exists():
        generate_data(str(DATA_PATH))

    raw_data = load_dataset(str(DATA_PATH))
    df = validate_data(raw_data)

except (OSError, ValueError, KeyError) as error:
    st.error(f"Unable to load hospital data: {error}")
    st.stop()


st.sidebar.header("Dashboard Filters")

departments = sorted(df["department"].unique())

selected_departments = st.sidebar.multiselect(
    "Select departments",
    departments,
    default=departments
)

min_date = df["date"].min().date()
max_date = df["date"].max().date()

date_range = st.sidebar.date_input(
    "Select date range",
    value=(min_date, max_date),
    min_value=min_date,
    max_value=max_date
)

if len(date_range) != 2:
    st.warning("Please select a start and end date.")
    st.stop()

start_date, end_date = date_range

if start_date > end_date:
    st.error("Start date cannot be after end date.")
    st.stop()

filtered = df[
    (df["department"].isin(selected_departments)) &
    (df["date"].dt.date >= start_date) &
    (df["date"].dt.date <= end_date)
]

if filtered.empty:
    st.warning("No records available for the selected filters.")
    st.stop()


# Key performance indicators

total_revenue = filtered["revenue"].sum()
total_appointments = filtered["appointments"].sum()
average_revenue = filtered["revenue"].mean()

col1, col2, col3 = st.columns(3)

col1.metric(
    "Total Revenue",
    f"₹{total_revenue:,.0f}"
)

col2.metric(
    "Total Appointments",
    f"{total_appointments:,}"
)

col3.metric(
    "Average Daily Revenue",
    f"₹{average_revenue:,.0f}"
)


# Monthly revenue chart

st.subheader("Monthly Revenue Trends")

monthly = (
    filtered.assign(
        month=filtered["date"].dt.to_period("M").astype(str)
    )
    .groupby("month", as_index=False)["revenue"]
    .sum()
)

fig1 = px.line(
    monthly,
    x="month",
    y="revenue",
    markers=True,
    title="Historical Monthly Revenue",
    labels={
        "month": "Month",
        "revenue": "Revenue (INR)"
    }
)

st.plotly_chart(fig1, use_container_width=True)


# Department revenue chart

st.subheader("Department-wise Revenue")

department_sales = (
    filtered.groupby("department", as_index=False)["revenue"]
    .sum()
)

fig2 = px.bar(
    department_sales,
    x="department",
    y="revenue",
    color="department",
    title="Revenue by Department"
)

st.plotly_chart(fig2, use_container_width=True)


# Appointment trends

st.subheader("Daily Appointment Trends")

fig3 = px.area(
    filtered,
    x="date",
    y="appointments",
    color="department",
    title="Daily Hospital Appointments"
)

st.plotly_chart(fig3, use_container_width=True)


# Revenue distribution

st.subheader("Revenue Distribution")

fig4 = px.box(
    filtered,
    x="department",
    y="revenue",
    color="department",
    title="Department Revenue Distribution"
)

st.plotly_chart(fig4, use_container_width=True)
# Data preview
with st.expander("View Historical Sales Data"):
    st.dataframe(filtered, use_container_width=True)

    csv = filtered.to_csv(index=False).encode("utf-8")

    st.download_button(
        "Download Filtered Data",
        data=csv,
        file_name="hospital_sales.csv",
        mime="text/csv"
    )


execution_time = time.perf_counter() - start_time

st.caption(
    f"Dashboard processing time: {execution_time:.3f} seconds"
)

st.caption("Hospital Analytics Dashboard | Level 12")
