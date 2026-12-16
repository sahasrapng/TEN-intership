
import numpy as np
import pandas as pd
import time


REQUIRED_COLUMNS = [
    "order_id",
    "order_date",
    "city",
    "category",
    "product",
    "quantity",
    "unit_price",
    "discount",
    "total_amount",
    "final_amount",
    "delivery_time",
    "status",
    "payment_method"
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

    numeric_columns = [
        "quantity",
        "unit_price",
        "discount",
        "total_amount",
        "final_amount",
        "delivery_time"
    ]

    for column in numeric_columns:
        data[column] = pd.to_numeric(
            data[column], errors="raise"
        )

    numeric_values = data[numeric_columns].to_numpy(dtype=float)

    if not np.isfinite(numeric_values).all():
        raise ValueError("Numeric data contains missing or infinite values.")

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

    expected_total = data["quantity"] * data["unit_price"]

    if not np.allclose(
        data["total_amount"],
        expected_total,
        rtol=1e-5,
        atol=0.01
    ):
        raise ValueError("Total amount does not match quantity * unit price.")

    expected_final = (
        data["total_amount"] * (1 - data["discount"])
    )

    if not np.allclose(
        data["final_amount"],
        expected_final,
        rtol=1e-5,
        atol=0.02
    ):
        raise ValueError("Final amount does not match applied discount.")

    if not data["status"].isin(
        ["Delivered", "Cancelled", "Pending"]
    ).all():
        raise ValueError("Invalid order status.")

    if data[["city", "category", "product", "payment_method"]].isna().any().any():
        raise ValueError("Category and descriptive fields cannot be missing.")

    parsed_dates = pd.to_datetime(
        data["order_date"], errors="coerce"
    )

    if parsed_dates.isna().any():
        raise ValueError("Invalid order dates found.")

    return True


def prepare_sales_data(df):
    validate_sales_data(df)

    data = df.copy()

    data["order_date"] = pd.to_datetime(data["order_date"])

    data["month"] = data["order_date"].dt.to_period("M").astype(str)

    data["day"] = data["order_date"].dt.date.astype(str)

    data["revenue"] = np.where(
        data["status"] == "Delivered",
        data["final_amount"],
        0
    )

    data["successful_order"] = (
        data["status"] == "Delivered"
    ).astype(int)

    return data


def calculate_kpis(df):
    if df.empty:
        raise ValueError("Cannot calculate KPIs on empty data.")

    delivered = df[df["status"] == "Delivered"]

    total_orders = len(df)
    delivered_orders = len(delivered)

    revenue = delivered["revenue"].sum()

    average_order_value = (
        revenue / delivered_orders if delivered_orders else 0
    )

    average_delivery_time = (
        delivered["delivery_time"].mean()
        if delivered_orders else 0
    )

    cancellation_rate = (
        (df["status"] == "Cancelled").mean() * 100
    )

    return {
        "total_orders": total_orders,
        "delivered_orders": delivered_orders,
        "total_revenue": round(float(revenue), 2),
        "average_order_value": round(float(average_order_value), 2),
        "average_delivery_time": round(float(average_delivery_time), 2),
        "cancellation_rate": round(float(cancellation_rate), 2)
    }


def get_daily_sales(df):
    return (
        df.groupby("day", as_index=False)
        .agg(
            revenue=("revenue", "sum"),
            orders=("order_id", "count")
        )
        .sort_values("day")
    )


def get_monthly_sales(df):
    return (
        df.groupby("month", as_index=False)
        .agg(
            revenue=("revenue", "sum"),
            orders=("order_id", "count")
        )
        .sort_values("month")
    )


def get_category_sales(df):
    return (
        df.groupby("category", as_index=False)
        .agg(
            revenue=("revenue", "sum"),
            quantity=("quantity", "sum")
        )
        .sort_values("revenue", ascending=False)
    )


def get_city_sales(df):
    return (
        df.groupby("city", as_index=False)
        .agg(
            revenue=("revenue", "sum"),
            orders=("order_id", "count")
        )
        .sort_values("revenue", ascending=False)
    )


def get_top_products(df, limit=10):
    if not isinstance(limit, int) or limit < 1:
        raise ValueError("Product limit must be a positive integer.")

    return (
        df.groupby("product", as_index=False)
        .agg(
            revenue=("revenue", "sum"),
            quantity=("quantity", "sum")
        )
        .sort_values("revenue", ascending=False)
        .head(limit)
    )


def measure_processing_time(df):
    start = time.perf_counter()

    prepared = prepare_sales_data(df)
    kpis = calculate_kpis(prepared)

    elapsed = time.perf_counter() - start

    return prepared, kpis, elapsed
