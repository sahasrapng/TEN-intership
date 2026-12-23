import numpy as np
import pandas as pd


REQUIRED_COLUMNS = [
    "transaction_id",
    "date",
    "category",
    "region",
    "payment_method",
    "amount",
]


def validate_sales_data(data: pd.DataFrame) -> None:
    """Validate transaction data before analysis."""
    if not isinstance(data, pd.DataFrame):
        raise TypeError("Input must be a pandas DataFrame")

    if data.empty:
        raise ValueError("Dataset cannot be empty")

    missing = set(REQUIRED_COLUMNS) - set(data.columns)
    if missing:
        raise ValueError(f"Missing columns: {sorted(missing)}")

    if data["transaction_id"].isna().any():
        raise ValueError("Transaction IDs cannot be missing")

    if data["transaction_id"].duplicated().any():
        raise ValueError("Transaction IDs must be unique")

    if data[REQUIRED_COLUMNS].isna().any().any():
        raise ValueError("Required fields cannot contain missing values")

    amounts = pd.to_numeric(data["amount"], errors="coerce")

    if amounts.isna().any() or not np.isfinite(amounts).all():
        raise ValueError("Amounts must be valid finite numbers")

    if (amounts < 0).any():
        raise ValueError("Amounts cannot be negative")

    if not pd.api.types.is_datetime64_any_dtype(data["date"]):
        try:
            pd.to_datetime(data["date"], errors="raise")
        except (ValueError, TypeError):
            raise ValueError("Dates must be valid")
