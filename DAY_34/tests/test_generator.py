
import pytest

from src.data_generator import generate_bookings


def sample_config():
    return {
        "record_count": 1000,
        "random_seed": 42,
        "missing_value_percentage": 8,
        "duplicate_percentage": 3,
        "outlier_percentage": 2
    }


def test_generates_expected_records():
    df = generate_bookings(sample_config())
    assert len(df) == 1000


def test_required_columns_exist():
    df = generate_bookings(sample_config())

    assert "booking_id" in df.columns
    assert "ticket_price" in df.columns
    assert "booking_status" in df.columns


def test_missing_values_are_introduced():
    df = generate_bookings(sample_config())
    assert df.isna().sum().sum() > 0


def test_invalid_record_count():
    config = sample_config()
    config["record_count"] = -10

    with pytest.raises(ValueError):
        generate_bookings(config)


def test_invalid_percentage():
    config = sample_config()
    config["missing_value_percentage"] = 110

    with pytest.raises(ValueError):
        generate_bookings(config)
