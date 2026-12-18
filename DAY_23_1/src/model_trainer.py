
"""Train and evaluate attendance prediction models."""

import json
from pathlib import Path

import joblib
import pandas as pd

from sklearn.compose import ColumnTransformer
from sklearn.ensemble import RandomForestRegressor
from sklearn.metrics import (
    r2_score,
    mean_absolute_error,
    mean_squared_error
)
from sklearn.model_selection import train_test_split
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder


TARGET = "future_attendance_percentage"

BASELINE_FEATURES = ["attendance_rate"]

EXCLUDED_FEATURES = [
    "student_id",
    TARGET
]


def calculate_metrics(actual, predicted):

    return {
        "r2_score": round(
            float(r2_score(actual, predicted)), 4
        ),
        "mae": round(
            float(mean_absolute_error(actual, predicted)), 4
        ),
        "rmse": round(
            float(mean_squared_error(actual, predicted) ** 0.5),
            4
        )
    }


def train_model(features, config):

    if len(features) < 10:
        raise ValueError("At least 10 students are required.")

    if TARGET not in features.columns:
        raise ValueError("Prediction target is missing.")

    if features[TARGET].isnull().any():
        raise ValueError("Prediction target contains missing values.")

    if not features[TARGET].between(0, 100).all():
        raise ValueError("Target percentages must be between 0 and 100.")

    if features["student_id"].duplicated().any():
        raise ValueError("Duplicate student IDs in feature dataset.")

    X = features.drop(columns=EXCLUDED_FEATURES)
    y = features[TARGET]

    if X.isnull().any().any():
        raise ValueError("Features contain missing values.")

    train_indices, test_indices = train_test_split(
        features.index,
        test_size=float(config["test_size"]),
        random_state=int(config["random_seed"])
    )

    X_train = X.loc[train_indices]
    X_test = X.loc[test_indices]

    y_train = y.loc[train_indices]
    y_test = y.loc[test_indices]

    def build_pipeline(selected_features):

        categorical = [
            column for column in selected_features
            if X[column].dtype == "object"
        ]

        numerical = [
            column for column in selected_features
            if column not in categorical
        ]

        preprocessing = ColumnTransformer(
            transformers=[
                (
                    "numeric",
                    "passthrough",
                    numerical
                ),
                (
                    "categorical",
                    OneHotEncoder(handle_unknown="ignore"),
                    categorical
                )
            ]
        )

        model = RandomForestRegressor(
            n_estimators=int(config["n_estimators"]),
            max_depth=int(config["max_depth"]),
            min_samples_leaf=2,
            random_state=int(config["random_seed"]),
            n_jobs=-1
        )

        return Pipeline([
            ("preprocessing", preprocessing),
            ("model", model)
        ])

    # Baseline model.
    baseline = build_pipeline(BASELINE_FEATURES)

    baseline.fit(
        X_train[BASELINE_FEATURES],
        y_train
    )

    baseline_predictions = baseline.predict(
        X_test[BASELINE_FEATURES]
    )

    baseline_metrics = calculate_metrics(
        y_test,
        baseline_predictions
    )

    # Engineered-feature model.
    engineered_features = list(X.columns)

    engineered_model = build_pipeline(engineered_features)

    engineered_model.fit(
        X_train[engineered_features],
        y_train
    )

    engineered_predictions = engineered_model.predict(
        X_test[engineered_features]
    )

    engineered_metrics = calculate_metrics(
        y_test,
        engineered_predictions
    )

    # Compare R-squared scores.
    improvement = (
        engineered_metrics["r2_score"]
        - baseline_metrics["r2_score"]
    )

    result = {
        "project": "Student Attendance Portal",
        "level": 23.1,
        "records_used": 55000,
        "students_used": int(len(features)),
        "prediction_target": TARGET,
        "training_students": int(len(train_indices)),
        "testing_students": int(len(test_indices)),
        "baseline_model": baseline_metrics,
        "engineered_model": engineered_metrics,
        "r2_improvement": round(improvement, 4),
        "r2_improvement_percentage_points": round(
            improvement * 100, 2
        ),
        "feature_engineering_effect": (
            "Improved"
            if improvement > 0
            else "No improvement"
            if improvement == 0
            else "Reduced"
        )
    }

    reports = Path("reports")
    reports.mkdir(parents=True, exist_ok=True)

    with open(
        config["comparison_file"],
        "w",
        encoding="utf-8"
    ) as file:
        json.dump(result, file, indent=4)

    # Save the trained model.
    joblib.dump(
        engineered_model,
        config["model_file"]
    )

    # Save feature importance.
    fitted_preprocessor = engineered_model.named_steps[
        "preprocessing"
    ]

    feature_names = fitted_preprocessor.get_feature_names_out()

    importance_values = engineered_model.named_steps[
        "model"
    ].feature_importances_

    importance = pd.DataFrame({
        "feature": feature_names,
        "importance": importance_values
    }).sort_values(
        "importance",
        ascending=False
    )

    importance.to_csv(
        config["importance_file"],
        index=False
    )

    return result
