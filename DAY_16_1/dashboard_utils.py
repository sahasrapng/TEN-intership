import numpy as np
import pandas as pd

REQUIRED_COLUMNS = [
    "transaction_id",
    "transaction_date",
    "product",
    "category",
    "region",
    "quantity",
    "unit_price",
    "discount",
    "revenue",
]


def validate_sales_data(df):
    if not isinstance(df, pd.DataFrame):
        raise ValueError("Input must be a pandas DataFrame.")

    if df.empty:
        raise ValueError("Sales data cannot be empty.")

    missing = [
        column for column in REQUIRED_COLUMNS
        if column not in df.columns
    ]

    if missing:
        raise ValueError(f"Missing columns: {missing}")

    result = df.copy()

    if result["transaction_id"].isna().any():
        raise ValueError("Transaction IDs cannot be empty.")

    if result["transaction_id"].duplicated().any():
        raise ValueError("Transaction IDs must be unique.")

    for column in ["product", "category", "region"]:
        if result[column].isna().any():
            raise ValueError(f"{column} cannot contain empty values.")

        if result[column].astype(str).str.strip().eq("").any():
            raise ValueError(f"{column} cannot contain blank values.")

    result["transaction_date"] = pd.to_datetime(
        result["transaction_date"],
        errors="coerce"
    )

    if result["transaction_date"].isna().any():
        raise ValueError("Invalid transaction dates found.")

    numeric_columns = [
        "quantity",
        "unit_price",
        "discount",
        "revenue",
    ]

    for column in numeric_columns:
        result[column] = pd.to_numeric(
            result[column],
            errors="coerce"
        )

        if not np.isfinite(result[column]).all():
            raise ValueError(f"{column} must contain finite numbers.")

    if (result["quantity"] <= 0).any():
        raise ValueError("Quantity must be positive.")

    if (result["unit_price"] < 0).any():
        raise ValueError("Unit price cannot be negative.")

    if ((result["discount"] < 0) | (result["discount"] > 1)).any():
        raise ValueError("Discount must be between 0 and 1.")

    if (result["revenue"] < 0).any():
        raise ValueError("Revenue cannot be negative.")

    expected_revenue = (
        result["quantity"]
        * result["unit_price"]
        * (1 - result["discount"])
    ).round(2)

    if not np.allclose(
        result["revenue"],
        expected_revenue,
        rtol=0,
        atol=0.01
    ):
        raise ValueError("Revenue calculation is inconsistent.")

    return result


def filter_sales(
    df,
    start_date=None,
    end_date=None,
    categories=None,
    regions=None
):
    result = validate_sales_data(df)

    if start_date is not None:
        start_date = pd.to_datetime(start_date)

        result = result[
            result["transaction_date"] >= start_date
        ]

    if end_date is not None:
        end_date = pd.to_datetime(end_date)

        result = result[
            result["transaction_date"] <= end_date
        ]

    if start_date is not None and end_date is not None:
        if start_date > end_date:
            raise ValueError("Start date cannot be after end date.")

    if categories:
        result = result[result["category"].isin(categories)]

    if regions:
        result = result[result["region"].isin(regions)]

    return result.reset_index(drop=True)


def monthly_sales(df):
    result = validate_sales_data(df)

    summary = (
        result.set_index("transaction_date")
        .resample("MS")
        .agg(
            revenue=("revenue", "sum"),
            transactions=("transaction_id", "count")
        )
        .reset_index()
    )

    summary.columns = [
        "month",
        "revenue",
        "transactions"
    ]

    return summary


def category_sales(df):
    result = validate_sales_data(df)

    return (
        result.groupby("category", as_index=False)["revenue"]
        .sum()
        .sort_values("revenue", ascending=False)
        .reset_index(drop=True)
    )


def top_products(df, limit=10):
    result = validate_sales_data(df)

    if not isinstance(limit, int) or limit <= 0:
        raise ValueError("Limit must be a positive integer.")

    return (
        result.groupby("product", as_index=False)["revenue"]
        .sum()
        .sort_values("revenue", ascending=False)
        .head(limit)
        .reset_index(drop=True)
    )
