
"""Sales data validation, preparation, analysis, and performance measurement."""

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

VALID_STATUSES = {"Delivered", "Cancelled", "Pending"}


def validate_sales_data(df):
    """Validate sales data and return True when all checks pass."""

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

    if data["order_id"].isna().any():
        raise ValueError("Order IDs cannot contain missing values.")

    if data["order_id"].duplicated().any():
        raise ValueError("Duplicate order IDs are not allowed.")

    for column in NUMERIC_COLUMNS:
        try:
            data[column] = pd.to_numeric(data[column], errors="raise")
        except (ValueError, TypeError) as exc:
            raise ValueError(
                f"Column '{column}' must contain numeric values."
            ) from exc

    numeric_values = data[NUMERIC_COLUMNS].to_numpy(dtype=float)

    if not np.isfinite(numeric_values).all():
        raise ValueError(
            "Numeric columns cannot contain missing or infinite values."
        )

    if (data["quantity"] <= 0).any():
        raise ValueError("Quantity must be greater than zero.")

    if (data["unit_price"] <= 0).any():
        raise ValueError("Unit price must be greater than zero.")

    if (data["delivery_time"] <= 0).any():
        raise ValueError("Delivery time must be greater than zero.")

    if not data["discount"].between(0, 1).all():
        raise ValueError("Discount must be between 0 and 1.")

    expected_total = (
        data["quantity"] * data["unit_price"]
    ).round(2)

    if not np.allclose(
        data["total_amount"].to_numpy(dtype=float),
        expected_total.to_numpy(dtype=float),
        atol=0.01,
    ):
        raise ValueError(
            "Total amount does not match quantity and unit price."
        )

    expected_final = (
        data["total_amount"] * (1 - data["discount"])
    ).round(2)

    if not np.allclose(
        data["final_amount"].to_numpy(dtype=float),
        expected_final.to_numpy(dtype=float),
        atol=0.01,
    ):
        raise ValueError(
            "Final amount does not match applied discount."
        )

    try:
        dates = pd.to_datetime(data["order_date"], errors="raise")
    except (ValueError, TypeError) as exc:
        raise ValueError("Order dates contain invalid values.") from exc

    if dates.isna().any():
        raise ValueError("Order dates cannot contain missing values.")

    if data["status"].isna().any():
        raise ValueError("Order status cannot contain missing values.")

    invalid_statuses = set(data["status"].unique()) - VALID_STATUSES

    if invalid_statuses:
        raise ValueError(
            f"Invalid order statuses: {sorted(invalid_statuses)}"
        )

    for column in ["city", "product", "category", "payment_method"]:
        if data[column].isna().any():
            raise ValueError(
                f"Column '{column}' cannot contain missing values."
            )

        if data[column].astype(str).str.strip().eq("").any():
            raise ValueError(
                f"Column '{column}' cannot contain empty values."
            )

    return True


def prepare_sales_data(df):
    """Validate and prepare sales data for analysis."""

    validate_sales_data(df)

    data = df.copy()

    data["order_date"] = pd.to_datetime(
        data["order_date"],
        errors="raise",
    )

    data["year"] = data["order_date"].dt.year
    data["month"] = data["order_date"].dt.month
    data["month_name"] = data["order_date"].dt.month_name()
    data["day"] = data["order_date"].dt.day
    data["day_name"] = data["order_date"].dt.day_name()
    data["weekday"] = data["order_date"].dt.day_of_week

    data["discount_amount"] = (
        data["total_amount"] - data["final_amount"]
    ).round(2)

    data["successful_order"] = (
        data["status"] == "Delivered"
    )

    data["revenue"] = data["final_amount"]

    data.loc[
        data["status"] == "Cancelled",
        "revenue"
    ] = 0

    data["revenue_per_item"] = (
        data["revenue"] / data["quantity"]
    ).round(2)

    data["delivery_time_category"] = pd.cut(
        data["delivery_time"],
        bins=[0, 30, 60, float("inf")],
        labels=["Fast", "Moderate", "Slow"],
        include_lowest=True,
    )

    return data


def calculate_kpis(df):
    """Calculate key performance indicators."""

    data = prepare_sales_data(df)

    total_orders = len(data)
    total_revenue = float(data["revenue"].sum())
    cancelled_orders = int(
        (data["status"] == "Cancelled").sum()
    )
    delivered_orders = int(
        (data["status"] == "Delivered").sum()
    )

    average_order_value = (
        total_revenue / total_orders if total_orders else 0
    )

    average_delivery_time = float(
        data["delivery_time"].mean()
    )

    cancellation_rate = (
        cancelled_orders / total_orders * 100
        if total_orders else 0
    )

    return {
        "total_orders": total_orders,
        "total_revenue": round(total_revenue, 2),
        "average_order_value": round(average_order_value, 2),
        "average_delivery_time": round(average_delivery_time, 2),
        "cancelled_orders": cancelled_orders,
        "delivered_orders": delivered_orders,
        "cancellation_rate": round(cancellation_rate, 2),
    }


def get_daily_sales(df):
    """Return revenue grouped by order date."""

    data = prepare_sales_data(df)

    return (
        data.groupby(data["order_date"].dt.date)["revenue"]
        .sum()
        .reset_index(name="revenue")
        .rename(columns={"order_date": "date"})
        .sort_values("date")
        .reset_index(drop=True)
    )


def get_monthly_sales(df):
    """Return revenue grouped by year and month."""

    data = prepare_sales_data(df)

    return (
        data.groupby(
            ["year", "month", "month_name"],
            as_index=False,
        )["revenue"]
        .sum()
        .sort_values(["year", "month"])
        .reset_index(drop=True)
    )


def get_category_sales(df):
    """Return revenue grouped by category."""

    data = prepare_sales_data(df)

    return (
        data.groupby("category", as_index=False)["revenue"]
        .sum()
        .sort_values("revenue", ascending=False)
        .reset_index(drop=True)
    )


def get_city_sales(df):
    """Return revenue grouped by city."""

    data = prepare_sales_data(df)

    return (
        data.groupby("city", as_index=False)["revenue"]
        .sum()
        .sort_values("revenue", ascending=False)
        .reset_index(drop=True)
    )


def get_top_products(df, limit=10):
    """Return the highest-revenue products."""

    if (
        not isinstance(limit, int)
        or isinstance(limit, bool)
        or limit <= 0
    ):
        raise ValueError(
            "Product limit must be a positive integer."
        )

    data = prepare_sales_data(df)

    return (
        data.groupby("product", as_index=False)["revenue"]
        .sum()
        .sort_values("revenue", ascending=False)
        .head(limit)
        .reset_index(drop=True)
    )


def measure_processing_time(df):
    """Measure data preparation and KPI calculation time."""

    start_time = time.perf_counter()

    prepared_data = prepare_sales_data(df)
    kpis = calculate_kpis(df)

    elapsed_time = time.perf_counter() - start_time

    return prepared_data, kpis, elapsed_time


# Backward-compatible function aliases.

calculate_sales_kpis = calculate_kpis
daily_sales = get_daily_sales
monthly_sales = get_monthly_sales
category_sales = get_category_sales
city_sales = get_city_sales
top_products = get_top_products
