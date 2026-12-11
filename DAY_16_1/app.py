import json
import time
from pathlib import Path
import pandas as pd
import plotly.express as px
import streamlit as st
from data_generator import generate_sales
from dashboard_utils import (
    validate_sales_data,
    filter_sales,
    monthly_sales,
    category_sales,
    top_products
)


BASE_DIR = Path(__file__).resolve().parent


st.set_page_config(
    page_title="E-commerce Sales Dashboard",
    page_icon="📊",
    layout="wide"
)


@st.cache_data
def load_settings():
    path = BASE_DIR / "config" / "settings.json"

    with path.open("r", encoding="utf-8") as file:
        settings = json.load(file)

    return settings


@st.cache_data
def load_default_data(count, seed, start_date, end_date):
    return generate_sales(
        count,
        seed,
        start_date,
        end_date
    )


def format_currency(value, symbol):
    return f"{symbol}{value:,.2f}"


def main():
    st.title("E-commerce Historical Sales Dashboard")
    st.caption(
        "Explore revenue, products, categories, and historical sales trends."
    )

    try:
        settings = load_settings()
    except (OSError, ValueError, json.JSONDecodeError):
        st.error("Unable to load dashboard configuration.")
        st.stop()

    currency = settings.get("currency_symbol", "₹")

    uploaded_file = st.sidebar.file_uploader(
        "Upload historical sales CSV",
        type=["csv"],
        help="CSV must contain the required transaction columns."
    )

    if uploaded_file is not None:
        if uploaded_file.size > 10 * 1024 * 1024:
            st.error("Upload limit is 10 MB.")
            st.stop()

        try:
            raw_data = pd.read_csv(uploaded_file)
            data = validate_sales_data(raw_data)
        except (ValueError, TypeError, UnicodeDecodeError,
                pd.errors.ParserError) as error:
            st.error(f"Invalid CSV file: {error}")
            st.stop()
    else:
        with st.spinner("Preparing 20,000 sample sales records..."):
            try:
                data = load_default_data(
                    settings["record_count"],
                    settings["random_seed"],
                    settings["start_date"],
                    settings["end_date"]
                )
                data = validate_sales_data(data)
            except (ValueError, TypeError, KeyError) as error:
                st.error(f"Unable to prepare sales data: {error}")
                st.stop()

    st.sidebar.header("Dashboard Filters")

    minimum_date = data["transaction_date"].min().date()
    maximum_date = data["transaction_date"].max().date()

    date_selection = st.sidebar.date_input(
        "Select date range",
        value=(minimum_date, maximum_date),
        min_value=minimum_date,
        max_value=maximum_date
    )

    if not isinstance(date_selection, (tuple, list)) or len(date_selection) != 2:
        st.info("Select both a start date and an end date.")
        st.stop()

    categories = sorted(data["category"].unique().tolist())
    regions = sorted(data["region"].unique().tolist())

    selected_categories = st.sidebar.multiselect(
        "Categories",
        categories,
        default=categories
    )

    selected_regions = st.sidebar.multiselect(
        "Regions",
        regions,
        default=regions
    )

    start_time = time.perf_counter()

    filtered = filter_sales(
        data,
        start_date=date_selection[0],
        end_date=date_selection[1],
        categories=selected_categories,
        regions=selected_regions
    )

    processing_time = time.perf_counter() - start_time

    if filtered.empty:
        st.warning("No transactions match the selected filters.")
        st.stop()

    st.caption(
        f"Showing {len(filtered):,} of {len(data):,} transactions."
    )

    total_revenue = filtered["revenue"].sum()
    total_orders = filtered["transaction_id"].nunique()
    total_quantity = filtered["quantity"].sum()
    average_order_value = total_revenue / total_orders

    first, second, third, fourth = st.columns(4)

    first.metric(
        "Total Revenue",
        format_currency(total_revenue, currency)
    )

    second.metric("Transactions", f"{total_orders:,}")

    third.metric("Units Sold", f"{total_quantity:,}")

    fourth.metric(
        "Average Transaction Value",
        format_currency(average_order_value, currency)
    )

    st.divider()

    st.subheader("Historical Sales Trends")

    monthly = monthly_sales(filtered)

    trend_chart = px.line(
        monthly,
        x="transaction_date",
        y="revenue",
        markers=True,
        title="Monthly Revenue Trend",
        labels={
            "transaction_date": "Month",
            "revenue": f"Revenue ({currency})"
        }
    )

    trend_chart.update_layout(hovermode="x unified")

    st.plotly_chart(
        trend_chart,
        use_container_width=True
    )

    left, right = st.columns(2)

    with left:
        st.subheader("Revenue by Category")

        category_data = category_sales(filtered)

        category_chart = px.bar(
            category_data,
            x="category",
            y="revenue",
            color="category",
            title="Category Revenue",
            labels={"revenue": f"Revenue ({currency})"}
        )

        st.plotly_chart(
            category_chart,
            use_container_width=True
        )

    with right:
        st.subheader("Revenue by Region")

        region_data = (
            filtered.groupby("region", as_index=False)["revenue"]
            .sum()
            .sort_values("revenue", ascending=False)
        )

        region_chart = px.pie(
            region_data,
            names="region",
            values="revenue",
            title="Regional Revenue Distribution"
        )

        st.plotly_chart(
            region_chart,
            use_container_width=True
        )

    st.divider()

    st.subheader("Top-Selling Products")

    product_data = top_products(filtered, limit=10)

    product_chart = px.bar(
        product_data,
        x="revenue",
        y="product",
        orientation="h",
        color="revenue",
        title="Top 10 Products by Revenue",
        labels={"revenue": f"Revenue ({currency})"}
    )

    product_chart.update_layout(
        yaxis={"categoryorder": "total ascending"}
    )

    st.plotly_chart(
        product_chart,
        use_container_width=True
    )

    st.subheader("Historical Sales Data")

    with st.expander("View transaction records"):
        st.dataframe(
            filtered,
            use_container_width=True,
            hide_index=True
        )

    csv_data = filtered.to_csv(index=False).encode("utf-8")

    st.download_button(
        "Download Filtered Sales CSV",
        data=csv_data,
        file_name="filtered_sales.csv",
        mime="text/csv"
    )

    st.caption(
        f"Dashboard filter processing time: {processing_time:.4f} seconds"
    )


if __name__ == "__main__":
    main()
