import numpy as np
import pandas as pd


def engineer_features(df):
    if df.empty:
        raise ValueError("Cannot engineer features from an empty dataset")

    required = {
        "experience_years",
        "applications",
        "posted_days_ago",
        "posting_date",
        "remote",
        "company_size_employees",
    }

    missing = required - set(df.columns)

    if missing:
        raise ValueError(f"Missing feature columns: {sorted(missing)}")

    result = df.copy()

    dates = pd.to_datetime(result["posting_date"], errors="coerce")

    if dates.isna().any():
        raise ValueError("Invalid posting dates found")

    # Experience transformations
    result["experience_squared"] = result["experience_years"] ** 2
    result["experience_remote_interaction"] = (
        result["experience_years"] * result["remote"]
    )

    # Application demand transformations
    result["application_rate"] = (
        result["applications"] / (result["posted_days_ago"] + 1)
    )
    result["log_applications"] = np.log1p(result["applications"])

    # Company-size transformation
    result["log_company_size"] = np.log1p(
        result["company_size_employees"]
    )

    # Date components
    result["posting_month"] = dates.dt.month
    result["posting_weekday"] = dates.dt.dayofweek

    result["month_sin"] = np.sin(
        2 * np.pi * result["posting_month"] / 12
    )
    result["month_cos"] = np.cos(
        2 * np.pi * result["posting_month"] / 12
    )

    # Recency component
    result["recency_score"] = np.exp(
        -result["posted_days_ago"] / 30
    )

    if result.select_dtypes(include="number").isna().any().any():
        raise ValueError("Feature engineering created missing values")

    return result
