import pandas as pd
import pytest

from src.data_generator import generate_sales
from src.analytics import (
    validate_sales,
    prepare_sales,
    calculate_kpis,
    monthly_sales,
    category_sales,
    daily_sales
)


@pytest.fixture
def sample_data():
    return generate_sales(1000, 42)


def test_valid_sales(sample_data):
    assert validate_sales(sample_data) is True


def test_empty_data():
    with pytest.raises(ValueError):
        validate_sales(pd.DataFrame())


def test_missing_column(sample_data):
    data = sample_data.drop(columns=["revenue"])

    with pytest.raises(ValueError):
        validate_sales(data)


def test_negative_quantity(sample_data):
    data = sample_data.copy()
    data.loc[0, "quantity"] = -1

    with pytest.raises(ValueError):
        validate_sales(data)


def test_invalid_discount(sample_data):
    data = sample_data.copy()
    data.loc[0, "discount_percent"] = 150

    with pytest.raises(ValueError):
        validate_sales(data)


def test_duplicate_booking_id(sample_data):
    data = sample_data.copy()
    data.loc[1, "booking_id"] = data.loc[0, "booking_id"]

    with pytest.raises(ValueError):
        validate_sales(data)


def test_kpis(sample_data):
    result = calculate_kpis(sample_data)

    assert result["total_bookings"] == 1000
    assert result["tickets_sold"] > 0
    assert result["total_revenue"] > 0


def test_monthly_sales(sample_data):
    result = monthly_sales(sample_data)

    assert {"month", "revenue", "bookings"}.issubset(result.columns)


def test_category_sales(sample_data):
    result = category_sales(sample_data)

    assert "event_category" in result.columns
    assert len(result) > 0


def test_daily_sales(sample_data):
    result = daily_sales(sample_data)

    assert {"booking_date", "revenue"}.issubset(result.columns)


def test_prepare_sales(sample_data):
    result = prepare_sales(sample_data)

    assert "month" in result.columns
    assert "weekday" in result.columns
    assert "year" in result.columns
