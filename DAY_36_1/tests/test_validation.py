import json
import pytest

from src.validation import load_config


def test_valid_config(tmp_path):
    config = {
        "record_count": 120000,
        "random_seed": 42,
        "start_date": "2024-01-01",
        "end_date": "2026-12-31",
        "output_file": "data/sales.csv",
        "performance_file": "reports/performance.json"
    }

    path = tmp_path / "config.json"
    path.write_text(json.dumps(config), encoding="utf-8")

    assert load_config(path)["record_count"] == 120000


def test_missing_config():
    with pytest.raises(FileNotFoundError):
        load_config("missing.json")


def test_invalid_json(tmp_path):
    path = tmp_path / "config.json"
    path.write_text("{invalid", encoding="utf-8")

    with pytest.raises(ValueError):
        load_config(path)


def test_invalid_record_count(tmp_path):
    config = {
        "record_count": -1,
        "random_seed": 42,
        "start_date": "2024-01-01",
        "end_date": "2026-12-31",
        "output_file": "data/sales.csv",
        "performance_file": "reports/performance.json"
    }

    path = tmp_path / "config.json"
    path.write_text(json.dumps(config), encoding="utf-8")

    with pytest.raises(ValueError):
        load_config(path)


def test_invalid_date_range(tmp_path):
    config = {
        "record_count": 1000,
        "random_seed": 42,
        "start_date": "2026-12-31",
        "end_date": "2024-01-01",
        "output_file": "data/sales.csv",
        "performance_file": "reports/performance.json"
    }

    path = tmp_path / "config.json"
    path.write_text(json.dumps(config), encoding="utf-8")

    with pytest.raises(ValueError):
        load_config(path)
