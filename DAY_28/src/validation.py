
import pandas as pd

FEATURES = [
    "age",
    "monthly_income",
    "monthly_spend",
    "savings_rate",
    "credit_utilization",
    "debt"
]

REQUIRED = ["customer_id", *FEATURES]


def validate_customers(df):

    if not isinstance(df, pd.DataFrame):
        raise TypeError("Input must be a DataFrame")

    missing = sorted(set(REQUIRED) - set(df.columns))

    if missing:
        raise ValueError(
            f"Missing columns: {', '.join(missing)}"
        )

    if df.empty:
        raise ValueError("Dataset is empty")

    if df["customer_id"].isna().any():
        raise ValueError("Customer IDs cannot be null")

    if df["customer_id"].duplicated().any():
        raise ValueError("Customer IDs must be unique")

    for col in FEATURES:

        if not pd.api.types.is_numeric_dtype(df[col]):
            raise TypeError(f"{col} must be numeric")

        if df[col].isna().any():
            raise ValueError(f"{col} contains missing values")

        if not df[col].map(
            lambda x: pd.notna(x) and abs(float(x)) != float("inf")
        ).all():
            raise ValueError(f"{col} contains non-finite values")

    for col in [
        "monthly_income",
        "monthly_spend",
        "debt"
    ]:
        if (df[col] < 0).any():
            raise ValueError(f"{col} cannot be negative")

    for col in ["savings_rate", "credit_utilization"]:
        if not df[col].between(0, 1).all():
            raise ValueError(f"{col} must be between 0 and 1")
