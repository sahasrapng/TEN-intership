import json
from pathlib import Path

import pandas as pd
from sklearn.linear_model import LinearRegression
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score
from sklearn.model_selection import train_test_split


TARGET = "salary"

BASE_NUMERIC = [
    "experience_years",
    "applications",
    "posted_days_ago",
    "remote",
    "company_size_employees",
]

ENGINEERED_NUMERIC = [
    "experience_squared",
    "experience_remote_interaction",
    "application_rate",
    "log_applications",
    "log_company_size",
    "posting_month",
    "posting_weekday",
    "month_sin",
    "month_cos",
    "recency_score",
]

CATEGORICAL = [
    "job_title",
    "job_type",
    "location",
]


def prepare_features(df, engineered=False):
    numeric_columns = BASE_NUMERIC.copy()

    if engineered:
        numeric_columns.extend(ENGINEERED_NUMERIC)

    columns = numeric_columns + CATEGORICAL

    missing = set(columns + [TARGET]) - set(df.columns)
    if missing:
        raise ValueError(f"Missing model columns: {sorted(missing)}")

    features = pd.get_dummies(
        df[columns],
        columns=CATEGORICAL,
        drop_first=True,
        dtype=float,
    )

    if not features.select_dtypes(include="number").notna().all().all():
        raise ValueError("Model features contain missing values")

    return features


def evaluate_model(df, test_size=0.2, random_seed=42):
    if len(df) < 10:
        raise ValueError("At least 10 records are required")

    if not 0 < test_size < 1:
        raise ValueError("test_size must be between 0 and 1")

    baseline_X = prepare_features(df, engineered=False)
    engineered_X = prepare_features(df, engineered=True)
    y = df[TARGET].astype(float)

    train_indices, test_indices = train_test_split(
        df.index,
        test_size=test_size,
        random_state=random_seed,
    )

    results = {}

    for name, features in [
        ("baseline", baseline_X),
        ("engineered", engineered_X),
    ]:
        model = LinearRegression()

        model.fit(
            features.loc[train_indices],
            y.loc[train_indices],
        )

        predictions = model.predict(features.loc[test_indices])
        actual = y.loc[test_indices]

        results[name] = {
            "r2": round(float(r2_score(actual, predictions)), 6),
            "mae": round(float(mean_absolute_error(actual, predictions)), 2),
            "rmse": round(
                float(mean_squared_error(actual, predictions) ** 0.5), 2
            ),
        }

    results["improvement_in_r2"] = round(
        results["engineered"]["r2"] - results["baseline"]["r2"],
        6,
    )

    results["records_used"] = int(len(df))
    results["test_size"] = test_size

    return results


def save_metrics(metrics, output_file):
    path = Path(output_file)
    path.parent.mkdir(parents=True, exist_ok=True)

    with path.open("w", encoding="utf-8") as file:
        json.dump(metrics, file, indent=4)
