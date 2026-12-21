
"""Core financial analysis functionality."""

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
    "type",
    "category",
    "amount",
    "payment_method",
    "description",
}


class FinanceDataError(ValueError):
    """Raised for invalid financial transaction data."""


def load_config(config_path="config.json"):
    path = Path(config_path)

    if not path.exists():
        raise FileNotFoundError(f"Configuration not found: {path}")

    with path.open("r", encoding="utf-8") as file:
        config = json.load(file)

    records = config.get("records", 65000)

    if not isinstance(records, int) or isinstance(records, bool):
        raise FinanceDataError("records must be an integer.")

    if records < 1:
        raise FinanceDataError("records must be positive.")

    contamination = config.get("anomaly_contamination", 0.02)

    if not 0 < contamination <= 0.5:
        raise FinanceDataError("Invalid anomaly contamination.")

    return config


def validate_transactions(df):
    if not isinstance(df, pd.DataFrame):
        raise FinanceDataError("Input must be a pandas DataFrame.")

    if df.empty:
        raise FinanceDataError("Transaction data cannot be empty.")

    missing = REQUIRED_COLUMNS - set(df.columns)

    if missing:
        raise FinanceDataError(
            f"Missing columns: {sorted(missing)}"
        )

    result = df.copy()

    result["date"] = pd.to_datetime(
        result["date"],
        errors="coerce",
    )

    result["amount"] = pd.to_numeric(
        result["amount"],
        errors="coerce",
    )

    if result["date"].isna().any():
        raise FinanceDataError("Invalid or missing dates.")

    if result["amount"].isna().any():
        raise FinanceDataError("Invalid or missing amounts.")

    if not np.isfinite(result["amount"]).all():
        raise FinanceDataError("Amounts must be finite.")

    if (result["amount"] < 0).any():
        raise FinanceDataError("Amounts cannot be negative.")

    if result["transaction_id"].isna().any():
        raise FinanceDataError("Transaction IDs cannot be missing.")

    if result["transaction_id"].duplicated().any():
        raise FinanceDataError("Duplicate transaction IDs found.")

    if not result["type"].isin(["Income", "Expense"]).all():
        raise FinanceDataError("Invalid transaction type.")

    if result["category"].isna().any():
        raise FinanceDataError("Categories cannot be missing.")

    if result["category"].astype(str).str.strip().eq("").any():
        raise FinanceDataError("Categories cannot be blank.")

    return result.sort_values("date").reset_index(drop=True)


def load_transactions(file_path):
    path = Path(file_path)

    if not path.exists():
        raise FileNotFoundError(f"File not found: {path}")

    try:
        df = pd.read_csv(path)
    except (pd.errors.ParserError, UnicodeDecodeError) as exc:
        raise FinanceDataError(f"Unable to read CSV: {exc}") from exc

    return validate_transactions(df)


def financial_summary(df):
    data = validate_transactions(df)

    income = data.loc[
        data["type"] == "Income", "amount"
    ].sum()

    expenses = data.loc[
        data["type"] == "Expense", "amount"
    ].sum()

    balance = income - expenses

    savings_rate = (
        balance / income * 100
        if income > 0
        else 0.0
    )

    return {
        "total_income": round(float(income), 2),
        "total_expenses": round(float(expenses), 2),
        "balance": round(float(balance), 2),
        "savings_rate": round(float(savings_rate), 2),
        "transaction_count": len(data),
    }


def category_summary(df):
    data = validate_transactions(df)

    expenses = data[data["type"] == "Expense"]

    return (
        expenses.groupby("category")["amount"]
        .sum()
        .sort_values(ascending=False)
        .reset_index()
    )


def monthly_summary(df):
    data = validate_transactions(df)

    data["month"] = data["date"].dt.to_period("M").astype(str)

    return (
        data.pivot_table(
            index="month",
            columns="type",
            values="amount",
            aggfunc="sum",
            fill_value=0,
        )
        .reset_index()
    )


def detect_anomalies(df, contamination=0.02):
    data = validate_transactions(df)

    if not 0 < contamination <= 0.5:
        raise FinanceDataError("Contamination must be between 0 and 0.5.")

    if len(data) < 2:
        raise FinanceDataError(
            "At least two records are required for anomaly detection."
        )

    values = data[["amount"]].to_numpy()

    model = IsolationForest(
        contamination=contamination,
        random_state=42,
        n_estimators=100,
    )

    predictions = model.fit_predict(values)

    result = data.copy()
    result["anomaly"] = predictions == -1

    return result


def run_benchmark(df):
    start = time.perf_counter()

    validated = validate_transactions(df)
    summary = financial_summary(validated)
    categories = category_summary(validated)
    monthly = monthly_summary(validated)

    elapsed = time.perf_counter() - start

    return {
        "records_processed": len(validated),
        "elapsed_seconds": round(elapsed, 4),
        "records_per_second": round(
            len(validated) / elapsed,
            2,
        ) if elapsed > 0 else 0,
        "summary": summary,
        "category_count": len(categories),
        "months_analyzed": len(monthly),
    }
