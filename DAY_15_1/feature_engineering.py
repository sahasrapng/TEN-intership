import numpy as np
import pandas as pd

REQUIRED_COLUMNS = [
    "category",
    "order_date",
    "original_price",
    "price",
    "stock",
    "warehouse_capacity",
    "rating",
    "marketing_spend",
    "sales"
]
def engineer_features(df):
    if not isinstance(df, pd.DataFrame):
        raise TypeError("Input must be a pandas DataFrame.")
    missing = set(REQUIRED_COLUMNS) - set(df.columns)
    if missing:
        raise ValueError(f"Missing columns: {sorted(missing)}")
    result = df.copy()
    if result.empty:
        raise ValueError("Dataset cannot be empty.")
    if result[REQUIRED_COLUMNS].isnull().any().any():
        raise ValueError("Dataset contains missing values.")
    numeric_columns = [
        "original_price", "price", "stock",
        "warehouse_capacity", "rating",
        "marketing_spend", "sales"
    ]
    for column in numeric_columns:
        values = pd.to_numeric(result[column], errors="coerce")
        if not np.isfinite(values.to_numpy(dtype=float)).all():
            raise ValueError(f"{column} contains invalid numeric values.")
        result[column] = values
    if (result["original_price"] <= 0).any():
        raise ValueError("Original price must be positive.")
    if (result["price"] < 0).any():
        raise ValueError("Price cannot be negative.")
    if (result["price"] > result["original_price"]).any():
        raise ValueError("Price cannot exceed original price.")
    if (result["warehouse_capacity"] <= 0).any():
        raise ValueError("Warehouse capacity must be positive.")
    if (result["stock"] < 0).any():
        raise ValueError("Stock cannot be negative.")
    if (result["marketing_spend"] < 0).any():
        raise ValueError("Marketing spend cannot be negative.")
    if (result["sales"] < 0).any():
        raise ValueError("Sales cannot be negative.")
    if not result["rating"].between(0, 5).all():
        raise ValueError("Rating must be between 0 and 5.")
    if result["category"].astype(str).str.strip().eq("").any():
        raise ValueError("Category cannot be empty.")
    dates = pd.to_datetime(result["order_date"], errors="coerce")
    if dates.isna().any():
        raise ValueError("Invalid order dates found.")
    result["order_date"] = dates
    result["discount_ratio"] = (
        (result["original_price"] - result["price"])
        / result["original_price"]
    )
    result["stock_availability_ratio"] = (
        result["stock"] / result["warehouse_capacity"]
    )
    result["marketing_per_price"] = (
        result["marketing_spend"] / (result["price"] + 1)
    )
    result["price_component"] = np.log1p(result["price"])
    result["price_band"] = pd.cut(
        result["price"],
        bins=[-np.inf, 50, 150, np.inf],
        labels=["Low", "Medium", "High"]
    ).astype(str)
    result["month"] = dates.dt.month
    result["day_of_week"] = dates.dt.dayofweek
    result["is_weekend"] = (
        dates.dt.dayofweek >= 5
    ).astype(int)
    result["month_sin"] = np.sin(
        2 * np.pi * result["month"] / 12
    )
    result["month_cos"] = np.cos(
        2 * np.pi * result["month"] / 12
    )
    result["discount_rating_interaction"] = (
        result["discount_ratio"] * result["rating"]
    )
    result["seasonal_component"] = (
        result["month_sin"] + result["month_cos"]
    )
    return result
