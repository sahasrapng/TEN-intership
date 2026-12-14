import numpy as np
import pandas as pd


REQUIRED_COLUMNS = {
    "order_id",
    "order_date",
    "distance_km",
    "order_value",
    "item_count",
    "prep_time",
    "traffic_level",
    "zone_code",
    "weather_code",
    "delivery_time"
}


def validate_data(data):
    if data is None or data.empty:
        raise ValueError("Dataset cannot be empty.")

    missing = REQUIRED_COLUMNS - set(data.columns)

    if missing:
        raise ValueError(f"Missing columns: {sorted(missing)}")

    numeric_columns = [
        "order_id",
        "distance_km",
        "order_value",
        "item_count",
        "prep_time",
        "traffic_level",
        "zone_code",
        "weather_code",
        "delivery_time"
    ]

    for column in numeric_columns:
        if not pd.api.types.is_numeric_dtype(data[column]):
            raise ValueError(f"{column} must contain numeric values.")

        if not np.isfinite(data[column].to_numpy(dtype=float)).all():
            raise ValueError(f"{column} contains invalid numeric values.")

    if (data["distance_km"] <= 0).any():
        raise ValueError("Distance must be positive.")

    if (data["item_count"] <= 0).any():
        raise ValueError("Item count must be positive.")

    if (data["order_value"] < 0).any():
        raise ValueError("Order value cannot be negative.")

    if (data["prep_time"] <= 0).any():
        raise ValueError("Preparation time must be positive.")

    if (data["delivery_time"] <= 0).any():
        raise ValueError("Delivery time must be positive.")

    dates = pd.to_datetime(data["order_date"], errors="coerce")

    if dates.isna().any():
        raise ValueError("order_date contains invalid dates.")


def create_features(data):
    validate_data(data)

    result = data.copy()
    dates = pd.to_datetime(result["order_date"])

    # Ratio features
    result["value_per_item"] = (
        result["order_value"] / result["item_count"]
    )

    result["distance_per_item"] = (
        result["distance_km"] / result["item_count"]
    )

    # Nonlinear features
    result["distance_squared"] = (
        result["distance_km"] ** 2
    )

    # Interaction features
    result["prep_traffic_interaction"] = (
        result["prep_time"] * result["traffic_level"]
    )

    result["weather_traffic_interaction"] = (
        result["weather_code"] * result["traffic_level"]
    )

    result["estimated_distance_load"] = (
        result["distance_km"] * result["traffic_level"]
    )

    # Date components
    result["order_month"] = dates.dt.month
    result["order_day"] = dates.dt.day
    result["order_weekday"] = dates.dt.dayofweek

    result["is_weekend"] = (
        dates.dt.dayofweek >= 5
    ).astype(int)

    return result


BASELINE_FEATURES = [
    "distance_km",
    "order_value",
    "item_count",
    "prep_time",
    "traffic_level",
    "zone_code",
    "weather_code"
]


ENGINEERED_FEATURES = BASELINE_FEATURES + [
    "value_per_item",
    "distance_per_item",
    "distance_squared",
    "prep_traffic_interaction",
    "order_month",
    "order_day",
    "order_weekday",
    "is_weekend",
    "weather_traffic_interaction",
    "estimated_distance_load"
]
