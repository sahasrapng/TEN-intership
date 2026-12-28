
import json
from pathlib import Path

import joblib
import numpy as np
import pandas as pd
from scipy.stats import zscore

from sklearn.compose import ColumnTransformer
from sklearn.preprocessing import OneHotEncoder, StandardScaler
from sklearn.pipeline import Pipeline
from sklearn.impute import SimpleImputer
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import train_test_split
from sklearn.metrics import (
    accuracy_score,
    precision_score,
    recall_score,
    f1_score,
    roc_auc_score,
    confusion_matrix
)


CATEGORICAL_FEATURES = [
    "event_type",
    "city",
    "booking_channel",
    "payment_method"
]

NUMERIC_FEATURES = [
    "ticket_price",
    "tickets",
    "days_before_event",
    "customer_age",
    "previous_bookings",
    "discount_percent",
    "total_amount"
]

FEATURES = CATEGORICAL_FEATURES + NUMERIC_FEATURES
TARGET = "booking_completed"


def statistical_analysis(df, output_path):
    values = df[NUMERIC_FEATURES].astype(float)

    scores = zscore(values, axis=0, nan_policy="omit")
    scores = np.nan_to_num(scores, nan=0.0)

    outlier_counts = {
        column: int((np.abs(scores[:, index]) > 3).sum())
        for index, column in enumerate(NUMERIC_FEATURES)
    }

    result = {
        "records_analysed": int(len(df)),
        "average_ticket_price": round(float(df["ticket_price"].mean()), 2),
        "average_booking_amount": round(float(df["total_amount"].mean()), 2),
        "booking_completion_rate": round(float(df[TARGET].mean()), 4),
        "outliers_by_feature": outlier_counts
    }

    Path(output_path).parent.mkdir(parents=True, exist_ok=True)

    with open(output_path, "w", encoding="utf-8") as file:
        json.dump(result, file, indent=4)

    return result


def train_booking_model(df, test_size=0.2, random_seed=42):
    if len(df) < 10:
        raise ValueError("At least 10 records are required for training")

    if df[TARGET].nunique() != 2:
        raise ValueError("Training requires both target classes")

    X = df[FEATURES]
    y = df[TARGET].astype(int)

    X_train, X_test, y_train, y_test = train_test_split(
        X,
        y,
        test_size=test_size,
        random_state=random_seed,
        stratify=y
    )

    numeric_pipeline = Pipeline([
        ("imputer", SimpleImputer(strategy="median")),
        ("scaler", StandardScaler())
    ])

    categorical_pipeline = Pipeline([
        ("imputer", SimpleImputer(strategy="most_frequent")),
        ("encoder", OneHotEncoder(handle_unknown="ignore"))
    ])

    preprocessor = ColumnTransformer([
        ("numeric", numeric_pipeline, NUMERIC_FEATURES),
        ("categorical", categorical_pipeline, CATEGORICAL_FEATURES)
    ])

    pipeline = Pipeline([
        ("preprocessor", preprocessor),
        ("classifier", LogisticRegression(max_iter=500, random_state=random_seed))
    ])

    pipeline.fit(X_train, y_train)

    predictions = pipeline.predict(X_test)
    probabilities = pipeline.predict_proba(X_test)[:, 1]

    metrics = {
        "records_processed": int(len(df)),
        "training_records": int(len(X_train)),
        "testing_records": int(len(X_test)),
        "accuracy": round(float(accuracy_score(y_test, predictions)), 4),
        "precision": round(float(precision_score(
            y_test, predictions, zero_division=0
        )), 4),
        "recall": round(float(recall_score(
            y_test, predictions, zero_division=0
        )), 4),
        "f1_score": round(float(f1_score(
            y_test, predictions, zero_division=0
        )), 4),
        "roc_auc": round(float(roc_auc_score(
            y_test, probabilities
        )), 4),
        "confusion_matrix": confusion_matrix(
            y_test, predictions
        ).tolist()
    }

    return pipeline, metrics


def save_model(model, output_path):
    Path(output_path).parent.mkdir(parents=True, exist_ok=True)
    joblib.dump(model, output_path)


def save_metrics(metrics, output_path):
    Path(output_path).parent.mkdir(parents=True, exist_ok=True)

    with open(output_path, "w", encoding="utf-8") as file:
        json.dump(metrics, file, indent=4)
