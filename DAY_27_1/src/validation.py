
"""Input and dataset validation."""

import pandas as pd

REQUIRED_COLUMNS = [
    "transaction_date",
    "monthly_income",
    "age",
    "dependents",
    "rent",
    "debt_payment",
    "financial_discipline",
    "income_volatility",
    "monthly_savings"
]


def validate_data(data):
    if not isinstance(data, pd.DataFrame):
        raise TypeError("Input must be a pandas DataFrame.")

    if data.empty:
        raise ValueError("Dataset cannot be empty.")

    missing = [
        col for col in REQUIRED_COLUMNS
        if col not in data.columns
    ]

    if missing:
        raise ValueError(f"Missing columns: {missing}")

    if data[REQUIRED_COLUMNS].isnull().any().any():
        raise ValueError("Dataset contains missing values.")

    numeric_columns = [
        "monthly_income",
        "age",
        "dependents",
        "rent",
        "debt_payment",
        "financial_discipline",
        "income_volatility",
        "monthly_savings"
    ]

    for column in numeric_columns:
        if not pd.api.types.is_numeric_dtype(data[column]):
            raise ValueError(f"{column} must be numeric.")

    if not pd.to_datetime(
        data["transaction_date"], errors="coerce"
    ).notna().all():
        raise ValueError("Invalid transaction dates.")

    if (data["monthly_income"] <= 0).any():
        raise ValueError("Income must be positive.")

    if (data["rent"] < 0).any() or (data["debt_payment"] < 0).any():
        raise ValueError("Rent and debt payments cannot be negative.")

    if not data["financial_discipline"].between(0, 1).all():
        raise ValueError("Financial discipline must be between 0 and 1.")

    if not data["income_volatility"].between(0, 1).all():
        raise ValueError("Income volatility must be between 0 and 1.")

    if (data["dependents"] < 0).any():
        raise ValueError("Dependents cannot be negative.")

    return True
