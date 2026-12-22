
"""Train and compare baseline and engineered regression models."""

import pandas as pd

from sklearn.linear_model import LinearRegression
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score
from sklearn.model_selection import train_test_split


TARGET = "monthly_savings"


def train_and_compare(data, base_features, engineered_features, test_size=0.2):
    if len(data) < 20:
        raise ValueError("At least 20 records are required for modeling.")

    if not 0 < test_size < 1:
        raise ValueError("test_size must be between 0 and 1.")

    if TARGET not in data.columns:
        raise ValueError(f"Missing target column: {TARGET}")

    if TARGET in base_features or TARGET in engineered_features:
        raise ValueError("Target leakage detected in feature list.")

    X_base = data[base_features]
    X_engineered = data[engineered_features]
    y = data[TARGET]

    X_base_train, X_base_test, y_train, y_test = train_test_split(
        X_base,
        y,
        test_size=test_size,
        random_state=42
    )

    X_eng_train, X_eng_test, _, _ = train_test_split(
        X_engineered,
        y,
        test_size=test_size,
        random_state=42
    )

    baseline_model = LinearRegression()
    engineered_model = LinearRegression()

    baseline_model.fit(X_base_train, y_train)
    engineered_model.fit(X_eng_train, y_train)

    baseline_predictions = baseline_model.predict(X_base_test)
    engineered_predictions = engineered_model.predict(X_eng_test)

    baseline_r2 = r2_score(y_test, baseline_predictions)
    engineered_r2 = r2_score(y_test, engineered_predictions)

    metrics = {
        "records": int(len(data)),
        "training_records": int(len(X_base_train)),
        "testing_records": int(len(X_base_test)),
        "baseline_r2": float(baseline_r2),
        "engineered_r2": float(engineered_r2),
        "r2_improvement": float(engineered_r2 - baseline_r2),
        "baseline_mae": float(mean_absolute_error(
            y_test, baseline_predictions
        )),
        "engineered_mae": float(mean_absolute_error(
            y_test, engineered_predictions
        )),
        "baseline_rmse": float(mean_squared_error(
            y_test, baseline_predictions
        ) ** 0.5),
        "engineered_rmse": float(mean_squared_error(
            y_test, engineered_predictions
        ) ** 0.5),
        "baseline_feature_count": int(len(base_features)),
        "engineered_feature_count": int(len(engineered_features))
    }

    predictions = pd.DataFrame({
        "actual_savings": y_test.to_numpy(),
        "baseline_prediction": baseline_predictions,
        "engineered_prediction": engineered_predictions
    })

    return metrics, predictions, engineered_model
