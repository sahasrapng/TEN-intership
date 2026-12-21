import numpy as np
import pandas as pd
import pytest

from src.data_generator import generate_dirty_transactions
from src.data_cleaner import (
    DataCleaningError,
    inspect_dataset,
    calculate_standard_deviation,
    identify_outliers,
    clean_transactions
)


def test_generate_70000_records():
    df = generate_dirty_transactions(70000, seed=42)
    assert len(df) >= 70000


def test_generator_reproducibility():
    first = generate_dirty_transactions(300, seed=42)
    second = generate_dirty_transactions(300, seed=42)

    pd.testing.assert_frame_equal(first, second)


def test_invalid_record_count():
    with pytest.raises(ValueError):
        generate_dirty_transactions(10)


def test_inspection_detects_missing_values(dirty_data):
    report = inspect_dataset(dirty_data)

    assert "missing_values" in report
    assert sum(report["missing_values"].values()) > 0


def test_inspection_detects_duplicates(dirty_data):
    report = inspect_dataset(dirty_data)

    assert report["duplicate_rows"] > 0


def test_inspection_rejects_empty_data():
    with pytest.raises(DataCleaningError):
        inspect_dataset(pd.DataFrame())


def test_inspection_rejects_non_dataframe():
    with pytest.raises(DataCleaningError):
        inspect_dataset([])


def test_inspection_rejects_missing_columns():
    with pytest.raises(DataCleaningError):
        inspect_dataset(pd.DataFrame({"amount": [100]}))


def test_standard_deviation():
    df = pd.DataFrame({
        "amount": [10, 20, 30],
        "balance": [100, 200, 300]
    })

    result = calculate_standard_deviation(df)

    assert result["amount"]["standard_deviation"] == pytest.approx(10)
    assert result["balance"]["standard_deviation"] == pytest.approx(100)


def test_standard_deviation_empty_values():
    df = pd.DataFrame({
        "amount": [np.nan, np.nan],
        "balance": [np.nan, np.nan]
    })

    result = calculate_standard_deviation(df)

    assert result["amount"]["standard_deviation"] is None


def test_outlier_identification():
    df = pd.DataFrame({
        "amount": [10, 11, 10, 12, 11, 1000]
    })

    result = identify_outliers(df, threshold=1.5)

    assert result["amount_outlier"].iloc[-1]


def test_outlier_invalid_threshold(dirty_data):
    with pytest.raises(ValueError):
        identify_outliers(dirty_data, threshold=0)


def test_cleaning_removes_duplicate_ids(dirty_data):
    cleaned, report = clean_transactions(dirty_data)

    assert not cleaned["transaction_id"].duplicated().any()


def test_cleaning_handles_missing_values(dirty_data):
    cleaned, report = clean_transactions(dirty_data)

    assert not cleaned[["amount", "balance"]].isna().any().any()
    assert not cleaned[["category", "payment_method"]].isna().any().any()


def test_cleaning_handles_invalid_amounts(dirty_data):
    cleaned, report = clean_transactions(dirty_data)

    assert (cleaned["amount"] >= 0).all()


def test_cleaning_normalizes_categories(dirty_data):
    cleaned, report = clean_transactions(dirty_data)

    assert all(
        value == value.strip()
        for value in cleaned["category"]
    )


def test_cleaning_report_contains_statistics(dirty_data):
    cleaned, report = clean_transactions(dirty_data)

    assert "standard_deviation_before" in report
    assert "standard_deviation_after" in report


def test_cleaning_report_contains_timing(dirty_data):
    cleaned, report = clean_transactions(dirty_data)

    assert report["processing_time_seconds"] >= 0
    assert report["records_per_second"] > 0


def test_forward_fill():
    df = generate_dirty_transactions(300, seed=42)

    cleaned, report = clean_transactions(
        df,
        fill_method="ffill"
    )

    assert not cleaned["amount"].isna().any()


def test_backward_fill():
    df = generate_dirty_transactions(300, seed=42)

    cleaned, report = clean_transactions(
        df,
        fill_method="bfill"
    )

    assert not cleaned["amount"].isna().any()


def test_invalid_fill_method(dirty_data):
    with pytest.raises(ValueError):
        clean_transactions(dirty_data, fill_method="random")


def test_cleaning_rejects_empty_data():
    with pytest.raises(DataCleaningError):
        clean_transactions(pd.DataFrame())


def test_cleaning_rejects_non_dataframe():
    with pytest.raises(DataCleaningError):
        clean_transactions("invalid")


def test_cleaning_rejects_missing_columns():
    with pytest.raises(DataCleaningError):
        clean_transactions(pd.DataFrame({"amount": [100]}))


def test_account_wise_fill_does_not_cross_accounts():
    df = pd.DataFrame({
        "transaction_id": ["T1", "T2", "T3"],
        "account_id": ["A", "A", "B"],
        "date": pd.to_datetime([
            "2025-01-01",
            "2025-01-02",
            "2025-01-01"
        ]),
        "category": ["Food", "Food", "Travel"],
        "payment_method": ["UPI", "UPI", "Cash"],
        "transaction_type": ["Expense"] * 3,
        "amount": [100.0, np.nan, np.nan],
        "balance": [500.0, np.nan, np.nan]
    })

    cleaned, report = clean_transactions(df)

    account_b = cleaned[cleaned["account_id"] == "B"]

    # Account B has no financial value to fill.
    assert account_b.empty


def test_constant_amounts_do_not_crash():
    df = pd.DataFrame({
        "transaction_id": ["T1", "T2", "T3"],
        "account_id": ["A", "A", "A"],
        "date": pd.to_datetime([
            "2025-01-01",
            "2025-01-02",
            "2025-01-03"
        ]),
        "category": ["Food"] * 3,
        "payment_method": ["UPI"] * 3,
        "transaction_type": ["Expense"] * 3,
        "amount": [100.0, 100.0, 100.0],
        "balance": [500.0, 500.0, 500.0]
    })

    cleaned, report = clean_transactions(df)

    assert len(cleaned) == 3


def test_invalid_threshold(dirty_data):
    with pytest.raises(ValueError):
        clean_transactions(dirty_data, threshold=-1)


def test_all_missing_financial_values():
    df = pd.DataFrame({
        "transaction_id": ["T1", "T2"],
        "account_id": ["A", "A"],
        "date": pd.to_datetime(["2025-01-01", "2025-01-02"]),
        "category": ["Food", "Food"],
        "payment_method": ["UPI", "UPI"],
        "transaction_type": ["Expense", "Expense"],
        "amount": [np.nan, np.nan],
        "balance": [np.nan, np.nan]
    })

    with pytest.raises(DataCleaningError):
        clean_transactions(df)
