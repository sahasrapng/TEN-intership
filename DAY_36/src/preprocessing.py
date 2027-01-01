import pandas as pd
from sklearn.preprocessing import StandardScaler


FEATURE_COLUMNS = [
    "recency_days",
    "bookings_count",
    "average_tickets",
    "average_spending",
    "weekend_booking_ratio",
    "discount_usage_ratio",
    "event_diversity"
]


def prepare_features(data):
    if not isinstance(data, pd.DataFrame):
        raise TypeError("Input must be a pandas DataFrame.")

    if data.empty:
        raise ValueError("Customer dataset cannot be empty.")

    missing = [col for col in FEATURE_COLUMNS if col not in data.columns]

    if missing:
        raise ValueError(f"Missing customer features: {missing}")

    features = data[FEATURE_COLUMNS].copy()

    if features.isnull().any().any():
        raise ValueError("Customer features contain missing values.")

    if not features.apply(lambda col: pd.api.types.is_numeric_dtype(col)).all():
        raise ValueError("All clustering features must be numeric.")

    if not features.map(lambda value: pd.notna(value) and abs(value) != float("inf")).all().all():
        raise ValueError("Customer features contain non-finite values.")

    scaler = StandardScaler()
    scaled = scaler.fit_transform(features)

    return scaled, scaler
