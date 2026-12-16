"""

Food Delivery Tracker - Sales Analysis

Provides:
- Sales data validation
- Data preparation
- KPI calculations
- Daily and monthly sales summaries
- Category and city analysis
- Top product analysis
- Processing time measurement
"""

import time

import numpy as np
import pandas as pd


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
    "Preparing",
    "Out for Delivery",
]
def validate_sales_data(df):

    if not isinstance(df, pd.DataFrame):
        raise TypeError("Input must be a pandas DataFrame.")

    if df.empty:
        raise ValueError("Sales dataset cannot be empty.")

    missing = set(REQUIRED_COLUMNS) - set(df.columns)

    if missing:
        raise ValueError(f"Missing columns: {sorted(missing)}")

    if df["order_id"].isna().any():
        raise ValueError("Order IDs cannot be missing.")

    if df["order_id"].duplicated().any():
        raise ValueError("Duplicate order IDs found.")

    data = df.copy()

    for column in NUMERIC_COLUMNS:
        try:
            data[column] = pd.to_numeric(
                data[column],
                errors="raise"
            )
        except (ValueError, TypeError) as exc:
            raise ValueError(
                f"{column} must contain numeric values."
            ) from exc

    numeric_values = data[NUMERIC_COLUMNS].to_numpy(
        dtype=float
    )

    if not np.isfinite(numeric_values).all():
        raise ValueError(
            "Numeric data contains missing or infinite values."
        )

    if (data["quantity"] <= 0).any():
        raise ValueError("Quantity must be positive.")

    if (data["unit_price"] <= 0).any():
        raise ValueError("Unit price must be positive.")

    if not data["discount"].between(0, 1).all():
        raise ValueError("Discount must be between 0 and 1.")

    if (data["total_amount"] < 0).any():
        raise ValueError("Total amount cannot be negative.")

    if (data["final_amount"] < 0).any():
        raise ValueError("Final amount cannot be negative.")

    if (data["delivery_time"] <= 0).any():
        raise ValueError("Delivery time must be positive.")

    # Validate total amount.
    expected_total = (
        data["quantity"] * data["unit_price"]
    ).round(2)

    if not np.allclose(
        data["total_amount"],
        expected_total,
        rtol=1e-5,
        atol=0.01
    ):
        raise ValueError(
            "Total amount does not match quantity * unit price."
        )
    expected_final = (
        data["total_amount"] * (1 - data["discount"])
    ).round(2)

    if not np.allclose(
        data["final_amount"],
        expected_final,
        rtol=1e-5,
        atol=0.02
    ):
        raise ValueError(
            "Final amount does not match applied discount."
        )
    try:
        dates = pd.to_datetime(
            data["order_date"],
            errors="raise"
        )
    except (ValueError, TypeError) as exc:
        raise ValueError("Invalid order date found.") from exc

    if dates.isna().any():
        raise ValueError("Order dates cannot be missing.")

    categorical_columns = [
        "city",
        "product",
        "category",
        "status",
        "payment_method",
    ]

    for column in categorical_columns:
        if data[column].isna().any():
            raise ValueError(
                f"{column} cannot contain missing values."
            )

        if data[column].astype(str).str.strip().eq("").any():
            raise ValueError(
                f"{column} cannot contain empty values."
            )

    if not data["status"].isin(VALID_STATUSES).all():
        raise ValueError("Invalid order status found.")

    return True

def prepare_sales_data(df):

    validate_sales_data(df)

    data = df.copy()

    data["order_date"] = pd.to_datetime(
        data["order_date"]
    )

    data["year"] = data["order_date"].dt.year
    data["month"] = data["order_date"].dt.month
    data["month_name"] = data["order_date"].dt.strftime("%B")
    data["day"] = data["order_date"].dt.day
    data["day_name"] = data["order_date"].dt.day_name()
    data["weekday"] = data["order_date"].dt.weekday

    data["revenue"] = data["final_amount"]

    data.loc[
        data["status"] == "Cancelled",
        "revenue"
    ] = 0

    data["discount_amount"] = (
        data["total_amount"] - data["final_amount"]
    ).round(2)

    data["revenue_per_item"] = (
        data["revenue"] / data["quantity"]
    ).replace([np.inf, -np.inf], 0).fillna(0)

    data["delivery_time_category"] = pd.cut(
        data["delivery_time"],
        bins=[0, 30, 60, float("inf")],
        labels=["Fast", "Moderate", "Slow"],
        include_lowest=True
    )

    return data
def calculate_kpis(df):

    data = prepare_sales_data(df)

    total_orders = int(len(data))

    total_revenue = float(data["revenue"].sum())

    average_order_value = (
        total_revenue / total_orders
        if total_orders else 0
    )

    average_delivery_time = float(
        data["delivery_time"].mean()
    )

    cancelled_orders = int(
        (data["status"] == "Cancelled").sum()
    )

    delivered_orders = int(
        (data["status"] == "Delivered").sum()
    )

    cancellation_rate = (
        cancelled_orders / total_orders * 100
        if total_orders else 0
    )

    return {
        "total_orders": total_orders,
        "total_revenue": round(total_revenue, 2),
        "average_order_value": round(
            average_order_value, 2
        ),
        "average_delivery_time": round(
            average_delivery_time, 2
        ),
        "cancelled_orders": cancelled_orders,
        "delivered_orders": delivered_orders,
        "cancellation_rate": round(
            cancellation_rate, 2
        ),
    }


def get_daily_sales(df):

    data = prepare_sales_data(df)

    result = (
        data.groupby(data["order_date"].dt.date)
        .agg(
            total_orders=("order_id", "count"),
            total_revenue=("revenue", "sum"),
        )
        .reset_index()
    )

    result = result.rename(
        columns={"order_date": "date"}
    )

    result["total_revenue"] = result[
        "total_revenue"
    ].round(2)

    return result
def get_monthly_sales(df):

    data = prepare_sales_data(df)

    result = (
        data.groupby(
            data["order_date"].dt.to_period("M")
        )
        .agg(
            total_orders=("order_id", "count"),
            total_revenue=("revenue", "sum"),
        )
        .reset_index()
    )

    result["month"] = result["order_date"].astype(str)

    result = result.drop(columns=["order_date"])

    result["total_revenue"] = result[
        "total_revenue"
    ].round(2)

    return result

def get_category_sales(df):

    data = prepare_sales_data(df)

    result = (
        data.groupby("category")
        .agg(
            total_orders=("order_id", "count"),
            total_revenue=("revenue", "sum"),
            total_quantity=("quantity", "sum"),
        )
        .reset_index()
        .sort_values(
            "total_revenue",
            ascending=False
        )
    )

    result["total_revenue"] = result[
        "total_revenue"
    ].round(2)

    return result

def get_city_sales(df):

    data = prepare_sales_data(df)

    result = (
        data.groupby("city")
        .agg(
            total_orders=("order_id", "count"),
            total_revenue=("revenue", "sum"),
            average_delivery_time=("delivery_time", "mean"),
        )
        .reset_index()
        .sort_values(
            "total_revenue",
            ascending=False
        )
    )

    result["total_revenue"] = result[
        "total_revenue"
    ].round(2)

    result["average_delivery_time"] = result[
        "average_delivery_time"
    ].round(2)

    return result

def get_top_products(df, limit=10):

    if (
        not isinstance(limit, int)
        or isinstance(limit, bool)
        or limit <= 0
    ):
        raise ValueError(
            "Product limit must be a positive integer."
        )

    data = prepare_sales_data(df)

    result = (
        data.groupby("product")
        .agg(
            total_orders=("order_id", "count"),
            total_quantity=("quantity", "sum"),
            total_revenue=("revenue", "sum"),
        )
        .reset_index()
        .sort_values(
            "total_revenue",
            ascending=False
        )
        .head(limit)
    )

    result["total_revenue"] = result[
        "total_revenue"
    ].round(2)

    return result

def measure_processing_time(df):

    start_time = time.perf_counter()

    prepared = prepare_sales_data(df)

    kpis = calculate_kpis(df)

    elapsed = time.perf_counter() - start_time

    return prepared, kpis, elapsed



calculate_sales_kpis = calculate_kpis
daily_sales = get_daily_sales
monthly_sales = get_monthly_sales
category_sales = get_category_sales
city_sales = get_city_sales
top_products = get_top_products
