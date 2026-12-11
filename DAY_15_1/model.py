import numpy as np
from sklearn.compose import ColumnTransformer
from sklearn.preprocessing import OneHotEncoder, StandardScaler
from sklearn.pipeline import Pipeline
from sklearn.linear_model import LinearRegression
from sklearn.model_selection import train_test_split
from sklearn.metrics import r2_score, mean_absolute_error


BASE_NUMERIC = [
    "original_price",
    "price",
    "stock",
    "rating",
    "marketing_spend"
]

ENGINEERED_NUMERIC = BASE_NUMERIC + [
    "discount_ratio",
    "stock_availability_ratio",
    "marketing_per_price",
    "price_component",
    "month",
    "day_of_week",
    "is_weekend",
    "month_sin",
    "month_cos",
    "discount_rating_interaction",
    "seasonal_component"
]


def build_model(numeric_columns):
    preprocessor = ColumnTransformer([
        ("numeric", StandardScaler(), numeric_columns),
        ("category", OneHotEncoder(handle_unknown="ignore"), ["category"])
    ])

    return Pipeline([
        ("preprocessor", preprocessor),
        ("regression", LinearRegression())
    ])


def train_and_compare(df, random_seed=42, test_size=0.2):
    if len(df) < 20:
        raise ValueError("At least 20 records are required.")

    if not 0 < test_size < 1:
        raise ValueError("test_size must be between 0 and 1.")

    y = df["sales"]

    X_baseline = df[BASE_NUMERIC + ["category"]]
    X_engineered = df[ENGINEERED_NUMERIC + ["category"]]

    indices = np.arange(len(df))

    train_idx, test_idx = train_test_split(
        indices,
        test_size=test_size,
        random_state=random_seed
    )

    baseline = build_model(BASE_NUMERIC)

    engineered = build_model(ENGINEERED_NUMERIC)

    baseline.fit(
        X_baseline.iloc[train_idx],
        y.iloc[train_idx]
    )

    engineered.fit(
        X_engineered.iloc[train_idx],
        y.iloc[train_idx]
    )

    baseline_predictions = baseline.predict(
        X_baseline.iloc[test_idx]
    )

    engineered_predictions = engineered.predict(
        X_engineered.iloc[test_idx]
    )

    baseline_r2 = r2_score(
        y.iloc[test_idx], baseline_predictions
    )

    engineered_r2 = r2_score(
        y.iloc[test_idx], engineered_predictions
    )

    results = {
        "baseline": {
            "r2": float(baseline_r2),
            "mae": float(mean_absolute_error(
                y.iloc[test_idx], baseline_predictions
            ))
        },
        "engineered": {
            "r2": float(engineered_r2),
            "mae": float(mean_absolute_error(
                y.iloc[test_idx], engineered_predictions
            ))
        },
        "r2_improvement": float(engineered_r2 - baseline_r2)
    }

    return results
