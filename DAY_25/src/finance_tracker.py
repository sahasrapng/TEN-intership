
"""Personal Finance Tracker processing module."""

import json
import time
from pathlib import Path

import numpy as np
import pandas as pd

from scipy.stats import zscore
from sklearn.ensemble import IsolationForest


REQUIRED_COLUMNS = {
    "transaction_id",
    "date",
    "transaction_type",
    "category",
    "description",
    "amount",
    "payment_method"
}

VALID_TYPES = {"income", "expense"}


class FinanceDataError(ValueError):
    """Invalid financial transaction data."""


def load_config(path="config.json"):

    try:
        with open(path, "r", encoding="utf-8") as file:
            config = json.load(file)

    except FileNotFoundError as exc:
        raise FinanceDataError(
            f"Configuration file not found: {path}"
        ) from exc

    except json.JSONDecodeError as exc:
        raise FinanceDataError(
            "Invalid configuration JSON."
        ) from exc

    if not isinstance(config, dict):
        raise FinanceDataError(
            "Configuration must be a JSON object."
        )

    records = config.get("records", 65000)

    if (
        not isinstance(records, int)
        or isinstance(records, bool)
        or records < 1
    ):
        raise FinanceDataError(
            "records must be a positive integer."
        )

    contamination = config.get(
        "anomaly_contamination", 0.02
    )

    if (
        not isinstance(contamination, (int, float))
        or not 0.001 <= contamination <= 0.5
    ):
        raise FinanceDataError(
            "Invalid anomaly contamination value."
        )

    return config


def validate_transactions(data):

    if not isinstance(data, pd.DataFrame):
        raise FinanceDataError(
            "Input must be a pandas DataFrame."
        )

    if data.empty:
        raise FinanceDataError(
            "Transaction dataset is empty."
        )

    missing = REQUIRED_COLUMNS - set(data.columns)

    if missing:
        raise FinanceDataError(
            f"Missing required columns: {sorted(missing)}"
        )

    clean = data.copy()

    clean["date"] = pd.to_datetime(
        clean["date"],
        errors="coerce"
    )

    clean["amount"] = pd.to_numeric(
        clean["amount"],
        errors="coerce"
    )

    if clean["date"].isna().any():
        raise FinanceDataError(
            "Invalid or missing transaction dates."
        )

    if (
        clean["amount"].isna().any()
        or not np.isfinite(clean["amount"]).all()
    ):
        raise FinanceDataError(
            "Amounts must be finite numeric values."
        )

    if (clean["amount"] <= 0).any():
        raise FinanceDataError(
            "Amounts must be greater than zero."
        )

    clean["transaction_type"] = (
        clean["transaction_type"]
        .astype(str)
        .str.strip()
        .str.lower()
    )

    if not set(clean["transaction_type"].unique()).issubset(
        VALID_TYPES
    ):
        raise FinanceDataError(
            "Transaction type must be income or expense."
        )

    text_columns = [
        "transaction_id",
        "category",
        "description",
        "payment_method"
    ]

    for column in text_columns:

        if (
            clean[column].isna().any()
            or clean[column].astype(str).str.strip().eq("").any()
        ):
            raise FinanceDataError(
                f"{column} cannot contain blank values."
            )

        clean[column] = (
            clean[column].astype(str).str.strip()
        )

    if clean["transaction_id"].duplicated().any():
        raise FinanceDataError(
            "Transaction IDs must be unique."
        )

    clean["amount"] = (
        clean["amount"].astype(float).round(2)
    )

    return (
        clean.sort_values("date")
        .reset_index(drop=True)
    )


def load_transactions(path):

    file_path = Path(path)

    if not file_path.exists():
        raise FinanceDataError(
            f"Transaction file not found: {file_path}"
        )

    if file_path.stat().st_size == 0:
        raise FinanceDataError(
            "Transaction file is empty."
        )

    try:
        data = pd.read_csv(file_path)

        return validate_transactions(data)

    except pd.errors.ParserError as exc:
        raise FinanceDataError(
            "Could not parse transaction CSV."
        ) from exc


def financial_summary(data):

    clean = validate_transactions(data)

    income = clean.loc[
        clean["transaction_type"] == "income",
        "amount"
    ].sum()

    expenses = clean.loc[
        clean["transaction_type"] == "expense",
        "amount"
    ].sum()

    balance = income - expenses

    savings_rate = (
        (balance / income) * 100
        if income > 0
        else 0
    )

    return {
        "total_income": round(float(income), 2),
        "total_expenses": round(float(expenses), 2),
        "balance": round(float(balance), 2),
        "transaction_count": len(clean),
        "average_transaction": round(
            float(clean["amount"].mean()), 2
        ),
        "savings_rate": round(float(savings_rate), 2)
    }


def category_summary(data):

    clean = validate_transactions(data)

    expenses = clean[
        clean["transaction_type"] == "expense"
    ]

    result = (
        expenses.groupby("category", as_index=False)["amount"]
        .sum()
        .sort_values("amount", ascending=False)
    )

    return result.reset_index(drop=True)


def monthly_summary(data):

    clean = validate_transactions(data)

    clean["month"] = (
        clean["date"].dt.to_period("M").dt.to_timestamp()
    )

    result = clean.pivot_table(
        index="month",
        columns="transaction_type",
        values="amount",
        aggfunc="sum",
        fill_value=0
    ).reset_index()

    for column in ["income", "expense"]:

        if column not in result.columns:
            result[column] = 0.0

    result["net_savings"] = (
        result["income"] - result["expense"]
    )

    return result.sort_values("month").reset_index(drop=True)


def detect_anomalies(
    data,
    contamination=0.02,
    random_state=42
):

    clean = validate_transactions(data)

    if not 0.001 <= contamination <= 0.5:
        raise ValueError(
            "Contamination must be between 0.001 and 0.5."
        )

    features = np.log1p(
        clean[["amount"]].to_numpy()
    )

    model = IsolationForest(
        contamination=contamination,
        random_state=random_state,
        n_jobs=-1
    )

    predictions = model.fit_predict(features)

    scores = zscore(
        features[:, 0],
        nan_policy="omit"
    )

    clean["z_score"] = np.nan_to_num(scores)

    clean["isolation_anomaly"] = (
        predictions == -1
    )

    clean["is_anomaly"] = (
        clean["isolation_anomaly"]
        | (np.abs(clean["z_score"]) >= 3)
    )

    return (
        clean[clean["is_anomaly"]]
        .sort_values("amount", ascending=False)
        .reset_index(drop=True)
    )


def run_benchmark(data, contamination=0.02):

    total_start = time.perf_counter()

    start = time.perf_counter()

    clean = validate_transactions(data)

    validation_time = (
        time.perf_counter() - start
    )

    start = time.perf_counter()

    summary = financial_summary(clean)

    categories = category_summary(clean)

    monthly = monthly_summary(clean)

    analytics_time = (
        time.perf_counter() - start
    )

    start = time.perf_counter()

    anomalies = detect_anomalies(
        clean,
        contamination
    )

    anomaly_time = (
        time.perf_counter() - start
    )

    total_time = (
        time.perf_counter() - total_start
    )

    return {
        "records_processed": len(clean),
        "validation_seconds": round(validation_time, 4),
        "analytics_seconds": round(analytics_time, 4),
        "anomaly_detection_seconds": round(anomaly_time, 4),
        "total_seconds": round(total_time, 4),
        "anomalies_found": len(anomalies),
        "category_count": len(categories),
        "months_covered": len(monthly),
        "summary": summary
    }
