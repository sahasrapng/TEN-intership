
"""Personal Finance Tracker unit and edge-case tests."""

import json

import numpy as np
import pandas as pd
import pytest

from src.data_generator import generate_transactions

from src.finance_tracker import (
    FinanceDataError,
    validate_transactions,
    financial_summary,
    category_summary,
    monthly_summary,
    detect_anomalies,
    run_benchmark,
    load_config
)


def test_generator_creates_65000_records():

    data = generate_transactions(
        65000,
        seed=42
    )

    assert len(data) == 65000
    assert data["transaction_id"].is_unique


def test_generator_rejects_invalid_count():

    for value in [0, -1, 1.5, True]:

        with pytest.raises(ValueError):

            generate_transactions(value)


def test_generator_is_reproducible():

    first = generate_transactions(100, seed=10)
    second = generate_transactions(100, seed=10)

    pd.testing.assert_frame_equal(first, second)


def test_validation_returns_clean_copy(sample_data):

    clean = validate_transactions(sample_data)

    assert clean is not sample_data
    assert len(clean) == len(sample_data)
    assert clean["date"].is_monotonic_increasing


def test_missing_column_fails(sample_data):

    broken = sample_data.drop(
        columns=["amount"]
    )

    with pytest.raises(FinanceDataError):

        validate_transactions(broken)


@pytest.mark.parametrize(
    "bad_amount",
    [0, -10, np.nan, np.inf, "invalid"]
)
def test_invalid_amount_fails(sample_data, bad_amount):

    broken = sample_data.copy()

    broken.loc[0, "amount"] = bad_amount

    with pytest.raises(FinanceDataError):

        validate_transactions(broken)


def test_invalid_date_fails(sample_data):

    broken = sample_data.copy()

    broken.loc[0, "date"] = "invalid-date"

    with pytest.raises(FinanceDataError):

        validate_transactions(broken)


def test_duplicate_transaction_id_fails(sample_data):

    broken = sample_data.copy()

    broken.loc[1, "transaction_id"] = (
        broken.loc[0, "transaction_id"]
    )

    with pytest.raises(FinanceDataError):

        validate_transactions(broken)


def test_blank_category_fails(sample_data):

    broken = sample_data.copy()

    broken.loc[0, "category"] = " "

    with pytest.raises(FinanceDataError):

        validate_transactions(broken)


def test_invalid_transaction_type_fails(sample_data):

    broken = sample_data.copy()

    broken.loc[0, "transaction_type"] = "transfer"

    with pytest.raises(FinanceDataError):

        validate_transactions(broken)


def test_empty_dataframe_fails(sample_data):

    empty = sample_data.iloc[0:0]

    with pytest.raises(FinanceDataError):

        validate_transactions(empty)


def test_non_dataframe_input_fails():

    with pytest.raises(FinanceDataError):

        validate_transactions([1, 2, 3])


def test_financial_summary(sample_data):

    result = financial_summary(sample_data)

    assert result["transaction_count"] == 300

    assert result["total_income"] >= 0

    assert result["total_expenses"] >= 0

    assert result["balance"] == round(
        result["total_income"] - result["total_expenses"],
        2
    )


def test_savings_rate_when_no_income():

    data = pd.DataFrame({
        "transaction_id": ["A"],
        "date": ["2026-01-01"],
        "transaction_type": ["expense"],
        "category": ["Food"],
        "description": ["Lunch"],
        "amount": [100],
        "payment_method": ["UPI"]
    })

    result = financial_summary(data)

    assert result["savings_rate"] == 0


def test_category_summary(sample_data):

    result = category_summary(sample_data)

    assert not result.empty

    assert result["amount"].is_monotonic_decreasing

    assert set(result["category"]).issubset(
        set(sample_data.loc[
            sample_data["transaction_type"] == "expense",
            "category"
        ])
    )


def test_monthly_summary(sample_data):

    result = monthly_summary(sample_data)

    assert "month" in result.columns

    assert "income" in result.columns

    assert "expense" in result.columns

    assert "net_savings" in result.columns

    assert np.allclose(
        result["net_savings"],
        result["income"] - result["expense"]
    )


def test_anomaly_detection(sample_data):

    result = detect_anomalies(sample_data)

    assert "is_anomaly" in result.columns

    assert "z_score" in result.columns

    assert "isolation_anomaly" in result.columns

    assert result["amount"].is_monotonic_decreasing


def test_invalid_contamination(sample_data):

    with pytest.raises(ValueError):

        detect_anomalies(
            sample_data,
            contamination=0.8
        )


def test_benchmark(sample_data):

    report = run_benchmark(sample_data)

    assert report["records_processed"] == 300

    assert report["total_seconds"] >= 0

    assert report["validation_seconds"] >= 0

    assert report["analytics_seconds"] >= 0

    assert report["anomaly_detection_seconds"] >= 0


def test_config_loads(tmp_path):

    config_path = tmp_path / "config.json"

    config_path.write_text(
        json.dumps({
            "records": 65000,
            "anomaly_contamination": 0.02
        }),
        encoding="utf-8"
    )

    config = load_config(config_path)

    assert config["records"] == 65000


def test_config_rejects_negative_records(tmp_path):

    config_path = tmp_path / "config.json"

    config_path.write_text(
        '{"records": -2}',
        encoding="utf-8"
    )

    with pytest.raises(FinanceDataError):

        load_config(config_path)


def test_config_rejects_invalid_contamination(tmp_path):

    config_path = tmp_path / "config.json"

    config_path.write_text(
        '{"records": 100, "anomaly_contamination": 0.9}',
        encoding="utf-8"
    )

    with pytest.raises(FinanceDataError):

        load_config(config_path)
