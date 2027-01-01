import pytest

from src.data_generator import generate_sales


def test_record_count():
    data = generate_sales(1000, 42)
    assert len(data) == 1000


def test_required_columns():
    data = generate_sales(1000, 42)

    expected = {
        "booking_id",
        "booking_date",
        "event_category",
        "ticket_type",
        "quantity",
        "unit_price",
        "discount_percent",
        "revenue",
        "payment_method"
    }

    assert expected.issubset(data.columns)


def test_no_missing_values():
    data = generate_sales(1000, 42)
    assert not data.isnull().any().any()


def test_reproducibility():
    first = generate_sales(1000, 42)
    second = generate_sales(1000, 42)

    assert first.equals(second)


def test_invalid_record_count():
    with pytest.raises(ValueError):
        generate_sales(0, 42)


def test_date_range():
    data = generate_sales(
        1000,
        42,
        "2025-01-01",
        "2025-12-31"
    )

    assert data["booking_date"].min() >= "2025-01-01"
    assert data["booking_date"].max() <= "2025-12-31"
