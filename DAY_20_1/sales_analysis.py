
"""
Food Delivery Tracker - Sales Analysis

Validates, prepares, and analyzes food delivery sales data.
Includes KPI calculations, sales summaries, and performance measurement.
"""

import time

import numpy as np
import pandas as pd


"""
Required columns in the input sales dataset.
"""

REQUIRED_COLUMNS = [
    "order_id",
    "order_date",
    "city",
    "product",
    "category",
    "quantity",
    "unit_price",
    "discount",
    "total_amount",
    "final_amount",
    "delivery_time",
    "status",
    "payment_method",
]

NUMERIC_COLUMNS = [
    "quantity",
    "unit_price",
    "discount",
    "total_amount",
    "final_amount",
    "delivery_time",
]

VALID_STATUSES = [
    "Delivered",
    "Cancelled",
    "Pending",
]


"""
Validate the input sales dataset.
"""


def validate_sales_data(df):
    """Validate sales data and return a cleaned copy."""

    if not isinstance(df, pd.DataFrame):
        raise TypeError("Input must be a pandas DataFrame.")

    if df.empty:
        raise ValueError("Sales dataset cannot be empty.")

    missing_columns = set(REQUIRED_COLUMNS) - set(df.columns)

    if missing_columns:
        raise ValueError(
            f"Missing required columns: {sorted(missing_columns)}"
        )

    data = df.copy()

    if data["order_id"].duplicated().any():
        raise ValueError("Duplicate order IDs are not allowed.")

    for column in NUMERIC_COLUMNS:
        data[column] = pd.to_numeric(
            data[column],
            errors="raise"
        )

    numeric_values = data[NUMERIC_COLUMNS].to_numpy(dtype=float)

    if not np.isfinite(numeric_values).all():
        raise ValueError("Numeric columns cannot contain missing or infinite values.")

    if data[NUMERIC_COLUMNS].isnull().any().any():
        raise ValueError("Numeric columns cannot contain missing values.")

    if (data["quantity"] <= 0).any():
        raise ValueError("Quantity must be greater than zero.")

    if (data["unit_price"] <= 0).any():
        raise ValueError("Unit price must be greater than zero.")

    if not data["discount"].between(0, 1).all():
        raise ValueError("Discount must be between 0 and 1.")

    if (data["delivery_time"] <= 0).any():
        raise ValueError("Delivery time must be greater than zero.")

    expected_total = (
        data["quantity"] * data["unit_price"]
    ).round(2)

    if not np.allclose(
        data["total_amount"],
        expected_total,
        atol=0.01
    ):
        raise ValueError("Total amount does not match quantity and unit price.")

    expected_final = (
        data["total_amount"] * (1 - data["discount"])
    ).round(2)

    if not np.allclose(
        data["final_amount"],
        expected_final,
        atol=0.01
    ):
        raise ValueError("Final amount does not match applied discount.")

    dates = pd.to_datetime(
        data["order_date"],
        errors="coerce"
    )

    if dates.isnull().any():
        raise ValueError("Invalid order dates found.")

    data["order_date"] = dates

    data["status"] = data["status"].astype(str).str.strip().str.title()

    if not data["status"].isin(VALID_STATUSES).all():
        raise ValueError("Invalid order status found.")

    for column in ["city", "product", "category", "payment_method"]:
        if data[column].isnull().any():
            raise ValueError(f"{column} cannot contain missing values.")

        data[column] = data[column].astype(str).str.strip()

        if (data[column] == "").any():
            raise ValueError(f"{column} cannot contain empty values.")

    return data


"""
Prepare the dataset for analysis by creating useful features.
"""


def prepare_sales_data(df):
    """Validate data and create additional analysis columns."""

    data = validate_sales_data(df)

    data["year"] = data["order_date"].dt.year
    data["month"] = data["order_date"].dt.month
    data["month_name"] = data["order_date"].dt.month_name()
    data["day"] = data["order_date"].dt.day
    data["day_name"] = data["order_date"].dt.day_name()
    data["weekday"] = data["order_date"].dt.day_of_week

    data["discount_amount"] = (
        data["total_amount"] - data["final_amount"]
    ).round(2)

    data["revenue"] = data["final_amount"]

    data.loc[
        data["status"] == "Cancelled",
        "revenue"
    ] = 0

    data["revenue_per_item"] = (
        data["revenue"] / data["quantity"]
    )

    data["successful_order"] = (
        data["status"] == "Delivered"
    ).astype(int)

    data["delivery_time_category"] = pd.cut(
        data["delivery_time"],
        bins=[0, 30, 60, float("inf")],
        labels=["Fast", "Moderate", "Slow"],
        include_lowest=True
    )

    return data


"""
Calculate the main business performance indicators.
"""


def calculate_kpis(df):
    """Calculate key performance indicators from sales data."""

    data = prepare_sales_data(df)

    total_orders = len(data)
    total_revenue = data["revenue"].sum()

    average_order_value = (
        total_revenue / total_orders
        if total_orders > 0
        else 0
    )

    average_delivery_time = data["delivery_time"].mean()

    cancelled_orders = (
        data["status"] == "Cancelled"
    ).sum()

    delivered_orders = (
        data["status"] == "Delivered"
    ).sum()

    cancellation_rate = (
        cancelled_orders / total_orders * 100
        if total_orders > 0
        else 0
    )

    return {
        "total_orders": int(total_orders),
        "total_revenue": round(float(total_revenue), 2),
        "average_order_value": round(float(average_order_value), 2),
        "average_delivery_time": round(float(average_delivery_time), 2),
        "cancelled_orders": int(cancelled_orders),
        "delivered_orders": int(delivered_orders),
        "cancellation_rate": round(float(cancellation_rate), 2),
    }


"""
Generate daily sales summaries.
"""


def get_daily_sales(df):
    """Group sales data by date."""

    data = df.copy()

    if "revenue" not in data.columns:
        data = prepare_sales_data(data)

    daily = (
        data.groupby(data["order_date"].dt.date)
        .agg(
            total_orders=("order_id", "count"),
            revenue=("revenue", "sum")
        )
        .reset_index()
    )

    daily = daily.rename(
        columns={"order_date": "date"}
    )

    daily["total_revenue"] = daily["revenue"]

    return daily.sort_values("date").reset_index(drop=True)


"""
Generate monthly sales summaries.
"""


def get_monthly_sales(df):
    """Group sales data by year and month."""

    data = df.copy()

    if "revenue" not in data.columns:
        data = prepare_sales_data(data)

    monthly = (
        data.groupby(["year", "month", "month_name"])
        .agg(
            total_orders=("order_id", "count"),
            total_revenue=("revenue", "sum")
        )
        .reset_index()
    )

    return monthly.sort_values(
        ["year", "month"]
    ).reset_index(drop=True)


"""
Generate category-wise sales summaries.
"""


def get_category_sales(df):
    """Calculate revenue and orders for each category."""

    data = df.copy()

    if "revenue" not in data.columns:
        data = prepare_sales_data(data)

    category_sales = (
        data.groupby("category")
        .agg(
            total_orders=("order_id", "count"),
            total_revenue=("revenue", "sum")
        )
        .reset_index()
    )

    return category_sales.sort_values(
        "total_revenue",
        ascending=False
    ).reset_index(drop=True)


"""
Generate city-wise sales summaries.
"""


def get_city_sales(df):
    """Calculate revenue and orders for each city."""

    data = df.copy()

    if "revenue" not in data.columns:
        data = prepare_sales_data(data)

    city_sales = (
        data.groupby("city")
        .agg(
            total_orders=("order_id", "count"),
            total_revenue=("revenue", "sum")
        )
        .reset_index()
    )

    return city_sales.sort_values(
        "total_revenue",
        ascending=False
    ).reset_index(drop=True)


"""
Find the highest-selling products.
"""


def get_top_products(df, limit=10):
    """Return the top products based on revenue."""

    if not isinstance(limit, int) or isinstance(limit, bool) or limit <= 0:
        raise ValueError("Product limit must be a positive integer.")

    data = df.copy()

    if "revenue" not in data.columns:
        data = prepare_sales_data(data)

    products = (
        data.groupby("product")
        .agg(
            total_orders=("order_id", "count"),
            total_quantity=("quantity", "sum"),
            total_revenue=("revenue", "sum")
        )
        .reset_index()
    )

    return products.sort_values(
        "total_revenue",
        ascending=False
    ).head(limit).reset_index(drop=True)


"""
Measure the time required to process the dataset.
"""


def measure_processing_time(df):
    """Measure preparation and KPI calculation time."""

    start_time = time.perf_counter()

    prepared = prepare_sales_data(df)

    kpis = {
        "total_orders": int(len(prepared)),
        "total_revenue": round(float(prepared["revenue"].sum()), 2),
        "average_order_value": round(
            float(prepared["revenue"].sum() / len(prepared)),
            2
        ),
    }

    elapsed_time = time.perf_counter() - start_time

    return {
        "prepared_data": prepared,
        "kpis": kpis,
        "processing_time_seconds": round(elapsed_time, 6),
    }


"""
Compatibility aliases for other project modules.
"""


calculate_sales_kpis = calculate_kpis
daily_sales = get_daily_sales
monthly_sales = get_monthly_sales
category_sales = get_category_sales
city_sales = get_city_sales
top_products = get_top_products
