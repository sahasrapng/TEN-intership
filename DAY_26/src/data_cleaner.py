import json
import time
from pathlib import Path

import numpy as np
import pandas as pd
from scipy import stats


REQUIRED_COLUMNS = {
    "transaction_id",
    "account_id",
    "date",
    "category",
    "payment_method",
    "transaction_type",
    "amount",
    "balance"
}


class DataCleaningError(Exception):
    """Raised when financial data cannot be cleaned safely."""


def inspect_dataset(df):
    """Return a report describing data-quality problems."""

    if not isinstance(df, pd.DataFrame):
        raise DataCleaningError("Input must be a pandas DataFrame")

    if df.empty:
        raise DataCleaningError("Dataset is empty")

    missing_columns = REQUIRED_COLUMNS - set(df.columns)

    if missing_columns:
        raise DataCleaningError(
            f"Missing required columns: {sorted(missing_columns)}"
        )

    return {
        "rows": int(len(df)),
        "columns": int(len(df.columns)),
        "missing_values": {
            key: int(value)
            for key, value in df.isna().sum().items()
        },
        "duplicate_rows": int(df.duplicated().sum()),
        "invalid_amounts": int(
            (pd.to_numeric(df["amount"], errors="coerce") < 0).sum()
        ),
        "data_types": {
            key: str(value)
            for key, value in df.dtypes.items()
        }
    }


def calculate_standard_deviation(df):
    """Evaluate amount and balance variation."""

    results = {}

    for column in ["amount", "balance"]:
        values = pd.to_numeric(
            df[column],
            errors="coerce"
        ).replace([np.inf, -np.inf], np.nan).dropna()

        if len(values) == 0:
            results[column] = {
                "mean": None,
                "standard_deviation": None,
                "minimum": None,
                "maximum": None
            }
            continue

        results[column] = {
            "mean": float(values.mean()),
            "standard_deviation": float(values.std(ddof=1)),
            "minimum": float(values.min()),
            "maximum": float(values.max())
        }

    return results


def identify_outliers(df, threshold=3):
    """Identify statistical outliers using z-scores."""

    if not isinstance(threshold, (int, float)) or threshold <= 0:
        raise ValueError("threshold must be greater than zero")

    result = df.copy()

    values = pd.to_numeric(
        result["amount"],
        errors="coerce"
    ).replace([np.inf, -np.inf], np.nan)

    valid = values.notna()

    result["amount_outlier"] = False

    if valid.sum() < 2:
        return result

    scores = pd.Series(
        np.nan,
        index=result.index,
        dtype="float64"
    )

    # Use SciPy's z-score calculation.
    scores.loc[valid] = stats.zscore(
        values.loc[valid],
        nan_policy="omit"
    )

    result.loc[valid, "amount_outlier"] = (
        scores.loc[valid].abs() > threshold
    )

    return result


def clean_transactions(df, fill_method="ffill_bfill", threshold=3):
    """
    Clean financial transactions using account-wise forward/backward fill.

    Invalid and non-finite financial amounts are treated as missing.
    Missing financial values are filled only within the same account.
    """

    if not isinstance(df, pd.DataFrame):
        raise DataCleaningError("Input must be a pandas DataFrame")

    if df.empty:
        raise DataCleaningError("Dataset is empty")

    missing_columns = REQUIRED_COLUMNS - set(df.columns)

    if missing_columns:
        raise DataCleaningError(
            f"Missing required columns: {sorted(missing_columns)}"
        )

    if fill_method not in {"ffill_bfill", "ffill", "bfill"}:
        raise ValueError("Unsupported fill method")

    if not isinstance(threshold, (int, float)) or threshold <= 0:
        raise ValueError("threshold must be greater than zero")

    start_time = time.perf_counter()

    result = df.copy()

    initial_rows = len(result)

    # Normalize dates and identifiers.
    result["date"] = pd.to_datetime(
        result["date"],
        errors="coerce"
    )

    for column in [
        "transaction_id",
        "account_id",
        "category",
        "payment_method",
        "transaction_type"
    ]:
        result[column] = result[column].astype("string").str.strip()

    # Remove rows without essential identifiers or valid dates.
    result = result.dropna(
        subset=["transaction_id", "account_id", "date"]
    )

    result = result[
        (result["transaction_id"] != "")
        & (result["account_id"] != "")
    ]

    # Keep the first occurrence of each transaction ID.
    result = result.drop_duplicates(
        subset=["transaction_id"],
        keep="first"
    )

    # Normalize category and payment method labels.
    for column in ["category", "payment_method"]:
        result[column] = (
            result[column]
            .str.strip()
            .str.title()
        )

    result["transaction_type"] = (
        result["transaction_type"]
        .str.strip()
        .str.title()
    )

    # Invalid amounts and balances become missing values.
    for column in ["amount", "balance"]:
        result[column] = pd.to_numeric(
            result[column],
            errors="coerce"
        )

        result[column] = result[column].replace(
            [np.inf, -np.inf],
            np.nan
        )

        result.loc[result[column] < 0, column] = np.nan

    # Capture statistical analysis before filling.
    before_fill_statistics = calculate_standard_deviation(result)

    # Flag outliers before imputation. Do not silently delete them.
    result = identify_outliers(result, threshold)

    # Sort transactions to preserve chronological fill order.
    result = result.sort_values(
        ["account_id", "date", "transaction_id"]
    ).reset_index(drop=True)

    # Fill financial values only within each account.
    grouped = result.groupby("account_id", sort=False)

    if fill_method == "ffill_bfill":
        result[["amount", "balance"]] = (
            grouped[["amount", "balance"]]
            .transform(lambda group: group.ffill().bfill())
        )

    elif fill_method == "ffill":
        result[["amount", "balance"]] = (
            grouped[["amount", "balance"]]
            .transform(lambda group: group.ffill())
        )

    elif fill_method == "bfill":
        result[["amount", "balance"]] = (
            grouped[["amount", "balance"]]
            .transform(lambda group: group.bfill())
        )

    # Missing categorical values are explicitly labelled.
    result["category"] = result["category"].fillna("Unknown")
    result["payment_method"] = (
        result["payment_method"].fillna("Unknown")
    )

    # Some accounts may have no valid financial values to fill.
    # Drop those unresolved records rather than inventing amounts.
    result = result.dropna(subset=["amount", "balance"])

    # Recalculate statistics after cleaning.
    after_fill_statistics = calculate_standard_deviation(result)

    # Final validation.
    if result.empty:
        raise DataCleaningError(
            "No valid transactions remain after cleaning"
        )

    if result[["amount", "balance"]].isna().any().any():
        raise DataCleaningError(
            "Financial columns still contain missing values"
        )

    if (result[["amount", "balance"]] < 0).any().any():
        raise DataCleaningError(
            "Negative financial values remain"
        )

    elapsed = time.perf_counter() - start_time

    report = {
        "input_rows": int(initial_rows),
        "output_rows": int(len(result)),
        "rows_removed": int(initial_rows - len(result)),
        "duplicates_remaining": int(
            result["transaction_id"].duplicated().sum()
        ),
        "missing_values_remaining": {
            key: int(value)
            for key, value in result.isna().sum().items()
        },
        "standard_deviation_before": before_fill_statistics,
        "standard_deviation_after": after_fill_statistics,
        "outliers_detected": int(result["amount_outlier"].sum()),
        "fill_method": fill_method,
        "processing_time_seconds": round(elapsed, 4),
        "records_per_second": round(
            initial_rows / elapsed, 2
        ) if elapsed > 0 else None
    }

    return result, report


def save_report(report, output_path):
    """Save the cleaning report as JSON."""

    path = Path(output_path)
    path.parent.mkdir(parents=True, exist_ok=True)

    with path.open("w", encoding="utf-8") as file:
        json.dump(report, file, indent=4, allow_nan=False)
