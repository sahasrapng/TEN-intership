import json

import pandas as pd
import pytest

from src.validation import load_config
from src.data_generator import generate_data
from src.analysis import (
    validate_data,
    perform_anova,
    create_boxplots
)
from src.performance import PerformanceTracker


def test_generate_record_count():
    data = generate_data(115000)
    assert len(data) == 115000


def test_unique_booking_ids():
    data = generate_data(1000)
    assert data["booking_id"].is_unique


def test_reproducible_data():
    first = generate_data(100, 42)
    second = generate_data(100, 42)
    pd.testing.assert_frame_equal(first, second)


def test_invalid_record_count():
    with pytest.raises(ValueError):
        generate_data(0)


def test_negative_record_count():
    with pytest.raises(ValueError):
        generate_data(-10)


def test_validate_data():
    data = generate_data(100)
    validate_data(data)


def test_empty_data():
    with pytest.raises(ValueError):
        validate_data(pd.DataFrame())


def test_missing_values():
    data = generate_data(100)
    data.loc[0, "booking_amount"] = None

    with pytest.raises(ValueError):
        validate_data(data)


def test_anova():
    data = generate_data(1000)
    result = perform_anova(data)

    assert result["f_statistic"] >= 0
    assert 0 <= result["p_value"] <= 1


def test_performance_tracker():
    tracker = PerformanceTracker()
    tracker.start()
    result = tracker.stop()

    assert result >= 0


def test_boxplots(tmp_path):
    data = generate_data(100)
    results = create_boxplots(data, tmp_path)

    assert "ticket_price" in results
    assert "booking_amount" in results
    assert "tickets_booked" in results
