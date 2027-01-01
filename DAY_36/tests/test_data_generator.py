import pytest

from src.data_generator import generate_customers


def test_record_count():
    data = generate_customers(1000, 42)
    assert len(data) == 1000


def test_required_columns():
    data = generate_customers(1000, 42)

    expected = {
        "customer_id",
        "recency_days",
        "bookings_count",
        "average_tickets",
        "average_spending",
        "weekend_booking_ratio",
        "discount_usage_ratio",
        "event_diversity"
    }

    assert expected.issubset(data.columns)


def test_no_missing_values():
    data = generate_customers(1000, 42)
    assert not data.isnull().any().any()


def test_reproducible_data():
    first = generate_customers(1000, 42)
    second = generate_customers(1000, 42)

    assert first.equals(second)


def test_invalid_record_count():
    with pytest.raises(ValueError):
        generate_customers(10, 42)
