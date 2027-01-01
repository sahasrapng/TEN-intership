from pathlib import Path

import pandas as pd
import plotly.express as px
import streamlit as st

from src.validation import load_config
from src.data_generator import generate_sales, save_sales
from src.analytics import (
    validate_sales,
    calculate_kpis,
    monthly_sales,
    category_sales,
    daily_sales
)


st.set_page_config(
    page_title="Event Ticket Booking Analytics",
    page_icon="🎟️",
    layout="wide"
)


@st.cache_data
def load_data():
    config = load_config()
    path = Path(config["output_file"])

    if not path.exists():
        data = generate_sales(
            config["record_count"],
            config["random_seed"],
            config["start_date"],
            config["end_date"]
        )
        save_sales(data, path)
    else:
        data = pd.read_csv(path, parse_dates=["booking_date"])

    validate_sales(data)
    return data


st.title("🎟️ Event Ticket Booking Analytics")
st.caption("Historical sales analysis and interactive performance dashboard")

try:
    data = load_data()
except (ValueError, FileNotFoundError, OSError) as exc:
    st.error(f"Unable to load sales data: {exc}")
    st.stop()

min_date = data["booking_date"].min().date()
max_date = data["booking_date"].max().date()

st.sidebar.header("Dashboard Filters")

date_range = st.sidebar.date_input(
    "Booking date range",
    value=(min_date, max_date),
    min_value=min_date,
    max_value=max_date
)

categories = sorted(data["event_category"].unique())

selected_categories = st.sidebar.multiselect(
    "Event categories",
    categories,
    default=categories
)

if len(date_range) != 2:
    st.warning("Select both a start date and an end date.")
    st.stop()

start_date, end_date = date_range

filtered = data[
    data["booking_date"].dt.date.between(start_date, end_date)
    & data["event_category"].isin(selected_categories)
].copy()

if filtered.empty:
    st.warning("No sales records match the selected filters.")
    st.stop()

kpis = calculate_kpis(filtered)

st.subheader("Sales Overview")

col1, col2, col3, col4 = st.columns(4)

col1.metric("Total Revenue", f"₹{kpis['total_revenue']:,.2f}")
col2.metric("Bookings", f"{kpis['total_bookings']:,}")
col3.metric("Tickets Sold", f"{kpis['tickets_sold']:,}")
col4.metric("Average Booking", f"₹{kpis['average_booking_value']:,.2f}")

st.divider()

st.subheader("Monthly Revenue Trends")

monthly = monthly_sales(filtered)

fig_monthly = px.line(
    monthly,
    x="month",
    y="revenue",
    markers=True,
    title="Monthly Ticket Revenue",
    labels={"month": "Month", "revenue": "Revenue (₹)"}
)

st.plotly_chart(fig_monthly, use_container_width=True)

left, right = st.columns(2)

with left:
    st.subheader("Revenue by Event Category")

    category = category_sales(filtered)

    fig_category = px.bar(
        category,
        x="event_category",
        y="revenue",
        color="event_category",
        title="Category-wise Revenue",
        labels={
            "event_category": "Event Category",
            "revenue": "Revenue (₹)"
        }
    )

    st.plotly_chart(fig_category, use_container_width=True)

with right:
    st.subheader("Ticket Type Distribution")

    ticket_data = (
        filtered.groupby("ticket_type", as_index=False)
        .agg(tickets=("quantity", "sum"))
    )

    fig_ticket = px.pie(
        ticket_data,
        names="ticket_type",
        values="tickets",
        hole=0.4,
        title="Tickets Sold by Type"
    )

    st.plotly_chart(fig_ticket, use_container_width=True)

st.subheader("Daily Sales Analysis")

daily = daily_sales(filtered)

fig_daily = px.area(
    daily,
    x="booking_date",
    y="revenue",
    title="Daily Revenue",
    labels={
        "booking_date": "Booking Date",
        "revenue": "Revenue (₹)"
    }
)

st.plotly_chart(fig_daily, use_container_width=True)

st.subheader("Payment Method Analysis")

payment = (
    filtered.groupby("payment_method", as_index=False)
    .agg(
        bookings=("booking_id", "count"),
        revenue=("revenue", "sum")
    )
)

fig_payment = px.bar(
    payment,
    x="payment_method",
    y="bookings",
    color="payment_method",
    title="Bookings by Payment Method"
)

st.plotly_chart(fig_payment, use_container_width=True)

with st.expander("View filtered sales records"):
    st.dataframe(filtered, use_container_width=True)

    csv = filtered.to_csv(index=False).encode("utf-8")

    st.download_button(
        "Download filtered sales CSV",
        data=csv,
        file_name="filtered_ticket_sales.csv",
        mime="text/csv"
    )

st.caption(f"Displaying {len(filtered):,} records from the selected filters.")
