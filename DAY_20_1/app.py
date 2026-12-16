
import time
import logging

import pandas as pd
import plotly.express as px
import streamlit as st

from config import (
    DATA_DIR,
    INPUT_FILE,
    N_RECORDS,
    PAGE_TITLE,
    PAGE_ICON,
    CURRENCY_SYMBOL,
    MAX_UPLOAD_SIZE_MB
)

from data_generator import generate_sales_data
from sales_analysis import (
    validate_sales_data,
    prepare_sales_data,
    calculate_kpis,
    get_daily_sales,
    get_monthly_sales,
    get_category_sales,
    get_city_sales,
    get_top_products
)


logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


st.set_page_config(
    page_title=PAGE_TITLE,
    page_icon=PAGE_ICON,
    layout="wide"
)


@st.cache_data(show_spinner="Loading sales data...")
def load_data():
    DATA_DIR.mkdir(parents=True, exist_ok=True)

    if INPUT_FILE.exists():
        return pd.read_csv(INPUT_FILE)

    df = generate_sales_data(N_RECORDS)
    df.to_csv(INPUT_FILE, index=False)

    return df


@st.cache_data(show_spinner="Processing sales...")
def process_data(df):
    start = time.perf_counter()

    prepared = prepare_sales_data(df)
    elapsed = time.perf_counter() - start

    return prepared, elapsed


def money(value):
    return f"{CURRENCY_SYMBOL}{value:,.2f}"


st.title("🍔 Food Delivery Tracker")
st.subheader("Historical Sales Analytics Dashboard")

st.markdown(
    "Analyze historical revenue, customer orders, "
    "product performance and delivery trends."
)


# ---------------- DATA LOADING ----------------

try:
    default_data = load_data()

    uploaded_file = st.sidebar.file_uploader(
        "Upload historical sales CSV",
        type=["csv"]
    )

    if uploaded_file is not None:
        if uploaded_file.size > MAX_UPLOAD_SIZE_MB * 1024 * 1024:
            st.error("Uploaded file exceeds the allowed size.")
            st.stop()

        if not uploaded_file.getvalue():
            st.error("Uploaded file is empty.")
            st.stop()

        try:
            raw_data = pd.read_csv(uploaded_file)
        except (pd.errors.ParserError, UnicodeDecodeError):
            st.error("Invalid CSV file.")
            st.stop()
    else:
        raw_data = default_data

    validate_sales_data(raw_data)

    data, processing_time = process_data(raw_data)

except (ValueError, TypeError, OSError, KeyError) as error:
    logger.exception("Dashboard data processing failed.")
    st.error(f"Unable to process sales data: {error}")
    st.stop()

except Exception:
    logger.exception("Unexpected dashboard error.")
    st.error("An unexpected error occurred while loading the dashboard.")
    st.stop()


# ---------------- SIDEBAR FILTERS ----------------

st.sidebar.header("Dashboard Filters")

cities = sorted(data["city"].unique().tolist())
categories = sorted(data["category"].unique().tolist())
statuses = sorted(data["status"].unique().tolist())

selected_cities = st.sidebar.multiselect(
    "Select Cities",
    cities,
    default=cities
)

selected_categories = st.sidebar.multiselect(
    "Select Categories",
    categories,
    default=categories
)

selected_statuses = st.sidebar.multiselect(
    "Select Order Status",
    statuses,
    default=statuses
)

min_date = data["order_date"].min().date()
max_date = data["order_date"].max().date()

selected_dates = st.sidebar.date_input(
    "Select Date Range",
    value=(min_date, max_date),
    min_value=min_date,
    max_value=max_date
)

if not selected_cities or not selected_categories or not selected_statuses:
    st.warning("Select at least one city, category and order status.")
    st.stop()

if not isinstance(selected_dates, (tuple, list)) or len(selected_dates) != 2:
    st.info("Please select both a start date and an end date.")
    st.stop()

start_date, end_date = selected_dates

if start_date > end_date:
    st.error("Start date cannot be after end date.")
    st.stop()


# ---------------- FILTER DATA ----------------

filtered = data[
    (data["city"].isin(selected_cities))
    & (data["category"].isin(selected_categories))
    & (data["status"].isin(selected_statuses))
    & (data["order_date"].dt.date >= start_date)
    & (data["order_date"].dt.date <= end_date)
].copy()

if filtered.empty:
    st.warning("No sales records match the selected filters.")
    st.stop()


# ---------------- KPI CARDS ----------------

kpis = calculate_kpis(filtered)

st.markdown("## Sales Overview")

col1, col2, col3 = st.columns(3)

col1.metric(
    "Total Orders",
    f"{kpis['total_orders']:,}"
)

col2.metric(
    "Delivered Orders",
    f"{kpis['delivered_orders']:,}"
)

col3.metric(
    "Total Revenue",
    money(kpis["total_revenue"])
)

col4, col5, col6 = st.columns(3)

col4.metric(
    "Average Order Value",
    money(kpis["average_order_value"])
)

col5.metric(
    "Avg Delivery Time",
    f"{kpis['average_delivery_time']:.1f} min"
)

col6.metric(
    "Cancellation Rate",
    f"{kpis['cancellation_rate']:.2f}%"
)


# ---------------- HISTORICAL SALES ----------------

st.markdown("---")
st.header("Historical Sales Trends")

daily_sales = get_daily_sales(filtered)
monthly_sales = get_monthly_sales(filtered)

tab1, tab2 = st.tabs(["Daily Sales", "Monthly Sales"])

with tab1:
    fig = px.line(
        daily_sales,
        x="day",
        y="revenue",
        markers=True,
        title="Daily Revenue Trend",
        labels={
            "day": "Date",
            "revenue": "Revenue (₹)"
        }
    )

    st.plotly_chart(fig, use_container_width=True)

with tab2:
    fig = px.bar(
        monthly_sales,
        x="month",
        y="revenue",
        color="revenue",
        title="Monthly Revenue",
        labels={
            "month": "Month",
            "revenue": "Revenue (₹)"
        }
    )

    st.plotly_chart(fig, use_container_width=True)


# ---------------- CATEGORY ANALYSIS ----------------

st.markdown("---")
st.header("Category Performance")

category_sales = get_category_sales(filtered)

col1, col2 = st.columns(2)

with col1:
    fig = px.pie(
        category_sales,
        names="category",
        values="revenue",
        hole=0.4,
        title="Revenue Distribution by Category"
    )

    st.plotly_chart(fig, use_container_width=True)

with col2:
    fig = px.bar(
        category_sales,
        x="category",
        y="quantity",
        title="Quantity Sold by Category",
        color="category"
    )

    st.plotly_chart(fig, use_container_width=True)


# ---------------- CITY ANALYSIS ----------------

st.markdown("---")
st.header("City-wise Sales Analysis")

city_sales = get_city_sales(filtered)

fig = px.bar(
    city_sales,
    x="city",
    y="revenue",
    color="city",
    title="Revenue by City",
    labels={"revenue": "Revenue (₹)"}
)

st.plotly_chart(fig, use_container_width=True)


# ---------------- PRODUCT ANALYSIS ----------------

st.markdown("---")
st.header("Top Selling Products")

top_products = get_top_products(filtered)

fig = px.bar(
    top_products,
    x="revenue",
    y="product",
    orientation="h",
    title="Top 10 Products by Revenue",
    color="revenue"
)

st.plotly_chart(fig, use_container_width=True)


# ---------------- DATA TABLE ----------------

st.markdown("---")
st.header("Historical Sales Records")

st.dataframe(
    filtered,
    use_container_width=True,
    hide_index=True
)

csv_data = filtered.to_csv(index=False).encode("utf-8")

st.download_button(
    label="Download Filtered Sales Data",
    data=csv_data,
    file_name="filtered_food_delivery_sales.csv",
    mime="text/csv"
)


# ---------------- PERFORMANCE ----------------

st.markdown("---")
st.header("Performance Monitoring")

st.metric(
    "Data Processing Time",
    f"{processing_time:.4f} seconds"
)

st.write(f"Records loaded: **{len(data):,}**")
st.write(f"Records after filters: **{len(filtered):,}**")

st.caption(
    "Processing time measures preparation and validation, "
    "not total browser rendering time."
)

st.success("Food Delivery Tracker dashboard loaded successfully.")
