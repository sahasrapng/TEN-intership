
"""Validate finance datasets."""

import pandas as pd

REQUIRED_COLUMNS = {
    "transaction_id",
    "date",
    "income",
    "category",
    "expenses",
    "savings",
    "month"
}


def validate_finance_data(df):

    if not isinstance(df, pd.DataFrame):
        raise TypeError("Input must be a pandas DataFrame")

    missing = REQUIRED_COLUMNS - set(df.columns)

    if missing:
        raise ValueError(
            f"Missing columns: {', '.join(sorted(missing))}"
        )

    if df.empty:
        raise ValueError("Dataset cannot be empty")

    if df["transaction_id"].isna().any():
        raise ValueError("Transaction IDs cannot be null")

    if df["transaction_id"].duplicated().any():
        raise ValueError("Transaction IDs must be unique")

    numeric = [
        "income",
        "expenses",
        "savings",
        "month"
    ]

    for column in numeric:

        if not pd.api.types.is_numeric_dtype(df[column]):
            raise TypeError(f"{column} must be numeric")

        if df[column].isna().any():
            raise ValueError(f"{column} contains missing values")

    if (df[["income", "expenses", "savings"]] < 0).any().any():
        raise ValueError("Financial values cannot be negative")

    categories = [
        "Food",
        "Transport",
        "Shopping",
        "Entertainment",
        "Healthcare"
    ]

    if not df["category"].isin(categories).all():
        raise ValueError("Unknown expense category")
