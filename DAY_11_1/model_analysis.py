import json
import time
from pathlib import Path
import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.preprocessing import OneHotEncoder
from sklearn.impute import SimpleImputer
from sklearn.pipeline import Pipeline
from sklearn.linear_model import LinearRegression
from sklearn.metrics import r2_score
from sklearn.model_selection import train_test_split
from feature_engineering import engineer_features
BASE_DIR = Path(__file__).resolve().parent
def build_model(numeric_features, categorical_features):
    numeric_pipeline = Pipeline([
        ("imputer", SimpleImputer(strategy="median"))
    ])

    categorical_pipeline = Pipeline([
        ("imputer", SimpleImputer(strategy="most_frequent")),
        ("encoder", OneHotEncoder(handle_unknown="ignore"))
    ])

    preprocessing = ColumnTransformer([
        ("numeric", numeric_pipeline, numeric_features),
        ("categorical", categorical_pipeline, categorical_features)
    ])

    return Pipeline([
        ("preprocessing", preprocessing),
        ("regression", LinearRegression())
    ])


def compare_models(data):
    if not isinstance(data, pd.DataFrame) or data.empty:
        raise ValueError("A non-empty DataFrame is required")

    if "patient_satisfaction" not in data.columns:
        raise ValueError("Target column is missing")

    engineered = engineer_features(data)

    target = "patient_satisfaction"

    baseline_numeric = [
        "waiting_time",
        "consultation_time",
        "doctor_experience"
    ]

    engineered_numeric = baseline_numeric + [
        "wait_consult_ratio",
        "appointment_month",
        "appointment_weekday",
        "is_weekend",
        "total_service_time",
        "experience_squared"
    ]

    categorical = ["appointment_type", "department"]

    required = set(
        baseline_numeric + categorical + [target]
    )

    if not required.issubset(data.columns):
        raise ValueError("Required model columns are missing")

    X_train, X_test, y_train, y_test = train_test_split(
        data[list(required - {target})],
        data[target],
        test_size=0.2,
        random_state=42
    )

    engineered_X_train = engineer_features(X_train)
    engineered_X_test = engineer_features(X_test)

    baseline = build_model(baseline_numeric, categorical)
    enhanced = build_model(engineered_numeric, categorical)

    start = time.perf_counter()
    baseline.fit(X_train, y_train)
    baseline_time = time.perf_counter() - start

    baseline_score = r2_score(
        y_test,
        baseline.predict(X_test)
    )

    start = time.perf_counter()
    enhanced.fit(engineered_X_train, y_train)
    enhanced_time = time.perf_counter() - start

    enhanced_score = r2_score(
        y_test,
        enhanced.predict(engineered_X_test)
    )

    results = pd.DataFrame([
        {
            "model": "Baseline",
            "r_squared": baseline_score,
            "training_seconds": baseline_time
        },
        {
            "model": "Feature Engineered",
            "r_squared": enhanced_score,
            "training_seconds": enhanced_time
        }
    ])

    output_folder = BASE_DIR / "results"
    output_folder.mkdir(exist_ok=True)

    results.to_csv(output_folder / "model_comparison.csv", index=False)

    print(results.to_string(index=False))

    return results


if __name__ == "__main__":
    config = json.loads(
        (BASE_DIR / "config.json").read_text(encoding="utf-8")
    )

    dataset_path = BASE_DIR / config["output_folder"] / "appointments.csv"

    if not dataset_path.is_file():
        raise FileNotFoundError(
            "Dataset not found. Run generate_data.py first."
        )

    appointments = pd.read_csv(dataset_path)
    compare_models(appointments)
