import json
from pathlib import Path

import joblib
import pandas as pd

from sklearn.compose import ColumnTransformer
from sklearn.preprocessing import OneHotEncoder, StandardScaler
from sklearn.pipeline import Pipeline
from sklearn.impute import SimpleImputer
from sklearn.ensemble import RandomForestRegressor
from sklearn.linear_model import LinearRegression
from sklearn.metrics import r2_score, mean_absolute_error, mean_squared_error
from sklearn.model_selection import train_test_split


def train_model(data, config):

    target = config["target_column"]

    if target not in data.columns:
        raise ValueError("Target column not found")

    if data[target].isnull().any():
        raise ValueError("Target contains missing values")

    excluded = [
        target,
        "booking_id",
        "booking_date",
        "discount_amount",
        "service_fee",
        "gross_amount"
    ]

    features = data.drop(
        columns=excluded,
        errors="ignore"
    )

    categorical = features.select_dtypes(
        include=["object", "category"]
    ).columns.tolist()

    numerical = features.select_dtypes(
        include=["number", "bool"]
    ).columns.tolist()

    preprocessing = ColumnTransformer([
        (
            "numeric",
            Pipeline([
                ("imputer", SimpleImputer(strategy="median")),
                ("scaler", StandardScaler())
            ]),
            numerical
        ),
        (
            "categorical",
            Pipeline([
                ("imputer", SimpleImputer(strategy="most_frequent")),
                ("encoder", OneHotEncoder(handle_unknown="ignore"))
            ]),
            categorical
        )
    ])

    models = {
        "linear_regression": LinearRegression(),
        "random_forest": RandomForestRegressor(
            n_estimators=100,
            max_depth=12,
            min_samples_leaf=2,
            random_state=config["random_seed"],
            n_jobs=-1
        )
    }

    X_train, X_test, y_train, y_test = train_test_split(
        features,
        data[target],
        test_size=config["test_size"],
        random_state=config["random_seed"]
    )

    results = {}
    best_r2 = float("-inf")
    best_pipeline = None

    for name, estimator in models.items():

        pipeline = Pipeline([
            ("preprocessing", preprocessing),
            ("model", estimator)
        ])

        pipeline.fit(X_train, y_train)

        predictions = pipeline.predict(X_test)

        r2 = r2_score(y_test, predictions)

        results[name] = {
            "r2_score": float(r2),
            "mae": float(mean_absolute_error(y_test, predictions)),
            "rmse": float(mean_squared_error(
                y_test, predictions
            ) ** 0.5)
        }

        if r2 > best_r2:
            best_r2 = r2
            best_pipeline = pipeline

    model_path = Path(config["model_file"])
    model_path.parent.mkdir(parents=True, exist_ok=True)

    joblib.dump(best_pipeline, model_path)

    report_path = Path(config["model_report"])
    report_path.parent.mkdir(parents=True, exist_ok=True)

    with report_path.open("w", encoding="utf-8") as file:
        json.dump({
            "models": results,
            "best_model": max(
                results,
                key=lambda name: results[name]["r2_score"]
            ),
            "best_r2": best_r2
        }, file, indent=4)

    return results
