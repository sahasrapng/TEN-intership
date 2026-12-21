
import numpy as np
import pandas as pd
import pytest

from src.data_generator import generate_transactions
from src.finance_tracker import (
    FinanceDataError,
    category_summary,
    detect_anomalies,
    financial_summary,
    monthly_summary,
    run_benchmark,
    validate_transactions,
)


def test_generate_65000_records():
    df = generate_transactions(65000)
    assert len(df) == 65000


def test_generator_reproducibility():
    first = generate_transactions(100, seed=42)
    second = generate_transactions(100, seed=42)

    pd.testing.assert_frame_equal(first, second)


@pytest.mark.parametrize("count", [0, -1, 1.5, True])
def test_invalid_generator_count(count):
    with pytest.raises(ValueError):
        generate_transactions(count)


def test_validation_preserves_records(sample_transactions):
    result = validate_transactions(sample_transactions)

    assert len(result) == len(sample_transactions)
    assert result["date"].is_monotonic_increasing


def test_missing_column_fails(sample_transactions):
    bad = sample_transactions.drop(columns=["amount"])

    with pytest.raises(FinanceDataError):
        validate_transactions(bad)


def test_invalid_amount_fails(sample_transactions):
    bad = sample_transactions.copy()
    bad["amount"] = bad["amount"].astype(float)
    bad.loc[0, "amount"] = np.nan

    with pytest.raises(FinanceDataError):
        validate_transactions(bad)


def test_negative_amount_fails(sample_transactions):
    bad = sample_transactions.copy()
    bad.loc[0, "amount"] = -100

    with pytest.raises(FinanceDataError):
        validate_transactions(bad)


def test_infinite_amount_fails(sample_transactions):
    bad = sample_transactions.copy()
    bad.loc[0, "amount"] = np.inf

    with pytest.raises(FinanceDataError):
        validate_transactions(bad)


def test_invalid_date_fails(sample_transactions):
    bad = sample_transactions.copy()
    bad["date"] = bad["date"].astype(object)
    bad.loc[0, "date"] = "not-a-date"

    with pytest.raises(FinanceDataError):
        validate_transactions(bad)


def test_duplicate_transaction_id_fails(sample_transactions):
    bad = sample_transactions.copy()
    bad.loc[1, "transaction_id"] = bad.loc[0, "transaction_id"]

    with pytest.raises(FinanceDataError):
        validate_transactions(bad)


def test_invalid_type_fails(sample_transactions):
    bad = sample_transactions.copy()
    bad.loc[0, "type"] = "Unknown"

    with pytest.raises(FinanceDataError):
        validate_transactions(bad)


def test_blank_category_fails(sample_transactions):
    bad = sample_transactions.copy()
    bad.loc[0, "category"] = " "

    with pytest.raises(FinanceDataError):
        validate_transactions(bad)


def test_empty_dataframe_fails():
    with pytest.raises(FinanceDataError):
        validate_transactions(pd.DataFrame())


def test_non_dataframe_fails():
    with pytest.raises(FinanceDataError):
        validate_transactions([1, 2, 3])


def test_financial_summary(sample_transactions):
    result = financial_summary(sample_transactions)

    assert result["transaction_count"] == 300
    assert result["total_income"] >= 0
    assert result["total_expenses"] >= 0


def test_savings_rate_without_income(sample_transactions):
    data = sample_transactions.copy()
    data["type"] = "Expense"

    result = financial_summary(data)

    assert result["savings_rate"] == 0


def test_category_summary(sample_transactions):
    result = category_summary(sample_transactions)

    assert "category" in result.columns
    assert "amount" in result.columns


def test_monthly_summary(sample_transactions):
    result = monthly_summary(sample_transactions)

    assert "month" in result.columns
    assert len(result) > 0


def test_anomaly_detection(sample_transactions):
    result = detect_anomalies(sample_transactions)

    assert "anomaly" in result.columns
    assert result["anomaly"].dtype == bool


@pytest.mark.parametrize("contamination", [0, 0.6, -0.1])
def test_invalid_contamination(sample_transactions, contamination):
    with pytest.raises(FinanceDataError):
        detect_anomalies(sample_transactions, contamination)


def test_anomaly_detection_requires_two_rows():
    data = generate_transactions(1)

    with pytest.raises(FinanceDataError):
        detect_anomalies(data)


def test_benchmark_65000_records():
    data = generate_transactions(65000)

    result = run_benchmark(data)

    assert result["records_processed"] == 65000
    assert result["elapsed_seconds"] >= 0
    assert result["records_per_second"] >= 0
