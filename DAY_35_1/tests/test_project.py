import pandas as pd
import pytest

from src.data_generator import generate_data
from src.feature_engineering import engineer_features
from src.performance import PerformanceTracker


def test_record_count():
    data = generate_data(115000)
    assert len(data) == 115000


def test_unique_booking_ids():
    data = generate_data(1000)
    assert data["booking_id"].is_unique


def test_reproducibility():
    first = generate_data(100, 42)
    second = generate_data(100, 42)
    pd.testing.assert_frame_equal(first, second)


def test_invalid_record_count():
    with pytest.raises(ValueError):
        generate_data(0)


def test_negative_record_count():
    with pytest.raises(ValueError):
        generate_data(-5)


def test_feature_generation():
    data = engineer_features(generate_data(100))
    assert "discount_ratio" in data.columns
    assert "booking_month" in data.columns
    assert "is_weekend" in data.columns


def test_positive_booking_amount():
    data = generate_data(100)
    assert (data["booking_amount"] > 0).all()


def test_empty_feature_data():
    with pytest.raises(ValueError):
        engineer_features(pd.DataFrame())


def test_invalid_ticket_quantity():
    data = generate_data(100)
    data.loc[0, "tickets_booked"] = 0

    with pytest.raises(ValueError):
        engineer_features(data)


def test_performance_tracker():
    tracker = PerformanceTracker()
    tracker.start()
    assert tracker.stop() >= 0


def test_feature_ratios():
    data = engineer_features(generate_data(100))

    assert data["discount_ratio"].between(0, 1).all()
    assert data["service_fee_ratio"].ge(0).all()
