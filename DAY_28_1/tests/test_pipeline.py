import pandas as pd
import pytest

from src.data_generator import generate_sales_data
from src.pipeline import run_pipeline
from src.validation import validate_sales_data


def test_generates_80000_records():
    data = generate_sales_data(records=80000)
    assert len(data) == 80000


def test_generates_expected_columns():
    data = generate_sales_data(records=100)
    assert {
        "transaction_id",
        "date",
        "category",
        "region",
        "payment_method",
        "amount",
    }.issubset(data.columns)


def test_reproducible_data():
    first = generate_sales_data(records=100)
    second = generate_sales_data(records=100)
    pd.testing.assert_frame_equal(first, second)


def test_rejects_zero_records():
    with pytest.raises(ValueError):
        generate_sales_data(records=0)


def test_rejects_empty_dataset():
    with pytest.raises(ValueError):
        validate_sales_data(pd.DataFrame())


def test_rejects_missing_column():
    data = generate_sales_data(records=10).drop(columns=["amount"])
    with pytest.raises(ValueError):
        validate_sales_data(data)


def test_rejects_duplicate_ids():
    data = generate_sales_data(records=10)
    data.loc[1, "transaction_id"] = data.loc[0, "transaction_id"]

    with pytest.raises(ValueError):
        validate_sales_data(data)


def test_rejects_negative_amount():
    data = generate_sales_data(records=10)
    data.loc[0, "amount"] = -100

    with pytest.raises(ValueError):
        validate_sales_data(data)


def test_rejects_missing_amount():
    data = generate_sales_data(records=10)
    data.loc[0, "amount"] = float("nan")

    with pytest.raises(ValueError):
        validate_sales_data(data)


def test_pipeline_creates_outputs(tmp_path):
    config = {
        "records": 100,
        "random_state": 42,
        "start_date": "2024-01-01",
        "end_date": "2024-12-31",
        "data_dir": str(tmp_path / "data"),
        "output_dir": str(tmp_path / "reports"),
        "data_file": "sales.csv",
        "metrics_file": "metrics.json",
    }

    import json

    config_path = tmp_path / "config.json"
    config_path.write_text(json.dumps(config), encoding="utf-8")

    data, metrics = run_pipeline(config_path)

    assert len(data) == 100
    assert metrics["records_processed"] == 100
    assert metrics["runtime_seconds"] >= 0
    assert (tmp_path / "data" / "sales.csv").exists()
    assert (tmp_path / "reports" / "metrics.json").exists()
