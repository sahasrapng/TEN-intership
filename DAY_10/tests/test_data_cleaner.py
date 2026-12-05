
import pandas as pd
import pytest

from data_cleaner import clean_dataset, load_dataset


@pytest.fixture
def dirty_data():
    return pd.DataFrame({
        "appointment_id": [101, 102, 103, 103, 104],
        "doctor": [
            "Dr. Ananya",
            "Dr. Ananya",
            "Dr. Rahul",
            "Dr. Rahul",
            "Dr. Rahul"
        ],
        "department": [
            "Cardiology",
            "Cardiology",
            "Neurology",
            "Neurology",
            "Neurology"
        ],
        "appointment_date": [
            "2026-12-01",
            "2026-12-02",
            "2026-12-01",
            "2026-12-01",
            "2026-12-03"
        ],
        "patients": [20, None, 30, 30, 40],
        "waiting_time": [15, 20, None, None, 30]
    })


def test_forward_fill(dirty_data):
    cleaned = clean_dataset(dirty_data, "ffill")

    assert cleaned["patients"].notna().all()
    assert cleaned["waiting_time"].notna().all()


def test_backward_fill(dirty_data):
    cleaned = clean_dataset(dirty_data, "bfill")

    assert cleaned["patients"].notna().all()
    assert cleaned["waiting_time"].notna().all()


def test_duplicate_removal(dirty_data):
    cleaned = clean_dataset(dirty_data)

    assert cleaned["appointment_id"].is_unique


def test_invalid_fill_method(dirty_data):
    with pytest.raises(ValueError):
        clean_dataset(dirty_data, "random")


def test_missing_required_column(dirty_data):
    dirty_data = dirty_data.drop(columns=["doctor"])

    with pytest.raises(ValueError):
        clean_dataset(dirty_data)


def test_missing_file():
    with pytest.raises(FileNotFoundError):
        load_dataset("missing_file.csv")


def test_empty_dataset(tmp_path):
    file_path = tmp_path / "empty.csv"
    file_path.write_text("")

    with pytest.raises((ValueError, pd.errors.EmptyDataError)):
        load_dataset(file_path)
