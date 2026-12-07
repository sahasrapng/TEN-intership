import pandas as pd
from sklearn.preprocessing import StandardScaler

FEATURES = [
    "appointment_frequency",
    "waiting_time",
    "consultation_duration",
    "missed_appointments"
]


def preprocess_data(data):
    if not isinstance(data, pd.DataFrame):
        raise TypeError("Input must be a DataFrame")

    if data.empty:
        raise ValueError("Dataset cannot be empty")

    missing = set(FEATURES) - set(data.columns)

    if missing:
        raise ValueError(f"Missing columns: {sorted(missing)}")

    features = data[FEATURES].copy()

    for column in FEATURES:
        features[column] = pd.to_numeric(
            features[column], errors="raise"
        )

    if features.isna().any().any():
        raise ValueError("Missing feature values detected")

    if not (features.dtypes.apply(lambda x: x.kind in "iuf")).all():
        raise ValueError("Features must be numeric")

    if not features.map(
        lambda value: pd.notna(value) and abs(value) != float("inf")
    ).all().all():
        raise ValueError("Infinite or invalid values detected")

    if (features < 0).any().any():
        raise ValueError("Features cannot be negative")

    scaler = StandardScaler()
    scaled = scaler.fit_transform(features)

    return scaled, scaler
