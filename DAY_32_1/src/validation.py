
import numpy as np
import pandas as pd


REQUIRED_COLUMNS = {
    "sale_id",
    "job_category",
    "location",
    "recruitment_channel",
    "applications",
    "successful_hires",
    "average_fee",
    "revenue",
    "sale_date"
}


def validate_sales(df):
    missing = REQUIRED_COLUMNS - set(df.columns)

    if missing:
        raise ValueError(f"Missing columns: {sorted(missing)}")

    if df.empty:
        raise ValueError("Sales dataset cannot be empty")

    if df["sale_id"].isna().any():
        raise ValueError("Sale IDs cannot be missing")

    if df["sale_id"].duplicated().any():
        raise ValueError("Duplicate sale IDs found")

    numeric_columns = [
        "applications",
        "successful_hires",
        "average_fee",
        "revenue"
    ]

    for column in numeric_columns:
        if not pd.api.types.is_numeric_dtype(df[column]):
            raise ValueError(f"{column} must be numeric")

        if not np.isfinite(df[column].to_numpy(dtype=float)).all():
            raise ValueError(f"{column} contains invalid values")

        if (df[column] < 0).any():
            raise ValueError(f"{column} cannot contain negative values")

    if (df["successful_hires"] > df["applications"]).any():
        raise ValueError("Successful hires cannot exceed applications")

    if (df["average_fee"] <= 0).any():
        raise ValueError("Average fee must be positive")

    if not pd.api.types.is_datetime64_any_dtype(df["sale_date"]):
        raise ValueError("Sale date must be datetime")

    return True
