
import pandas as pd
import pytest

from src.data_cleaner import clean_bookings, detect_outliers


def sample_data():
    return pd.DataFrame({
        "booking_id": [1, 2, 2, 4],
        "event_id": [101, 102, 102, 104],
        "customer_age": [20, None, 30, 40],
        "ticket_price": [500, None, 700, 900],
        "tickets": [1, 2, 2, None],
        "venue_capacity": [1000, 2000, 2000, 3000],
        "city": ["Chennai", None, "Chennai", "Mumbai"],
        "booking_status": [
            "Confirmed", None, "Confirmed", "Pending"
        ],
        "event_date": [
            "2026-01-01",
            "2026-01-02",
            "2026-01-02",
            "2026-01-04"
        ]
    })


def test_duplicates_removed():
    result = clean_bookings(sample_data())
    assert result["booking_id"].is_unique


def test_missing_values_filled():
    result = clean_bookings(sample_data())
    assert result.isna().sum().sum() == 0


def test_forward_fill():
    result = clean_bookings(sample_data(), "ffill")
    assert result["city"].isna().sum() == 0


def test_backward_fill():
    result = clean_bookings(sample_data(), "bfill")
    assert result["city"].isna().sum() == 0


def test_invalid_strategy():
    with pytest.raises(ValueError):
        clean_bookings(sample_data(), "invalid")


def test_missing_required_column():
    df = sample_data().drop(columns=["booking_id"])

    with pytest.raises(ValueError):
        clean_bookings(df)


def test_outlier_detection():
    df = pd.DataFrame({
        "ticket_price": [100, 110, 120, 130, 140, 10000]
    })

    result = detect_outliers(df)
    assert result["outlier_count"] > 0
