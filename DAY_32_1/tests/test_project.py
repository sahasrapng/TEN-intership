
import json

import numpy as np
import pandas as pd
import pytest

from src.data_generator import generate_bookings
from src.validation import validate_config, validate_bookings
from src.model import (
    train_booking_model,
    statistical_analysis,
    save_model,
    save_metrics
)


def test_generate_105000_records():
    df = generate_bookings(105000)
    assert len(df) == 105000
    assert df["booking_id"].is_unique


def test_reproducible_data():
    first = generate_bookings(100, 42)
    second = generate_bookings(100, 42)
    pd.testing.assert_frame_equal(first, second)


@pytest.mark.parametrize("count", [0, -1, 1.5, True, "100"])
def test_invalid_record_count(count):
    with pytest.raises(ValueError):
        generate_bookings(count)


def test_validate_generated_data():
    df = generate_bookings(500)
    assert validate_bookings(df) is True


def test_empty_data():
    df = generate_bookings(10).iloc[0:0]
    with pytest.raises(ValueError):
        validate_bookings(df)


def test_duplicate_booking_ids():
    df = generate_bookings(10)
    df.loc[1, "booking_id"] = df.loc[0, "booking_id"]

    with pytest.raises(ValueError):
        validate_bookings(df)


def test_negative_ticket_price():
    df = generate_bookings(10)
    df.loc[0, "ticket_price"] = -100

    with pytest.raises(ValueError):
        validate_bookings(df)


def test_invalid_booking_status():
    df = generate_bookings(10)
    df.loc[0, "booking_completed"] = 3

    with pytest.raises(ValueError):
        validate_bookings(df)


def test_invalid_age():
    df = generate_bookings(10)
    df.loc[0, "customer_age"] = 10

    with pytest.raises(ValueError):
        validate_bookings(df)


def test_missing_column():
    df = generate_bookings(10).drop(columns=["city"])

    with pytest.raises(ValueError):
        validate_bookings(df)


def test_invalid_config():
    config = {
        "record_count": 105000,
        "random_seed": 42,
        "test_size": 1.5,
        "output_file": "data/test.csv",
        "model_file": "reports/model.joblib",
        "metrics_file": "reports/metrics.json",
        "performance_file": "reports/performance.json",
        "statistical_file": "reports/statistics.json",
        "min_records": 100,
        "max_records": 500000
    }

    with pytest.raises(ValueError):
        validate_config(config)


def test_model_training():
    df = generate_bookings(1000)
    model, metrics = train_booking_model(df)

    assert model is not None
    assert 0 <= metrics["accuracy"] <= 1
    assert 0 <= metrics["f1_score"] <= 1
    assert metrics["records_processed"] == 1000


def test_model_requires_both_classes():
    df = generate_bookings(100)
    df["booking_completed"] = 1

    with pytest.raises(ValueError):
        train_booking_model(df)


def test_model_requires_enough_records():
    df = generate_bookings(5)

    with pytest.raises(ValueError):
        train_booking_model(df)


def test_statistical_analysis(tmp_path):
    df = generate_bookings(100)
    output = tmp_path / "statistics.json"

    result = statistical_analysis(df, output)

    assert output.exists()
    assert result["records_analysed"] == 100
    assert "outliers_by_feature" in result


def test_save_model_and_metrics(tmp_path):
    df = generate_bookings(500)
    model, metrics = train_booking_model(df)

    model_path = tmp_path / "model.joblib"
    metrics_path = tmp_path / "metrics.json"

    save_model(model, model_path)
    save_metrics(metrics, metrics_path)

    assert model_path.exists()
    assert json.loads(metrics_path.read_text())["records_processed"] == 500
