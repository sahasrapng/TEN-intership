
import numpy as np
import pandas as pd
import pytest

from generate_data import generate_data
from feature_engineering import (
    validate_data,
    create_features,
    BASELINE_FEATURES,
    ENGINEERED_FEATURES
)
from model import train_and_compare


@pytest.fixture
def sample_data():
    config = {
        "record_count": 500,
        "random_seed": 42
    }

    return generate_data(config)


def test_generated_record_count(sample_data):
    assert len(sample_data) == 500


def test_generated_columns(sample_data):
    assert "delivery_time" in sample_data.columns
    assert "order_date" in sample_data.columns


def test_valid_data(sample_data):
    validate_data(sample_data)


def test_empty_data():
    with pytest.raises(ValueError):
        validate_data(pd.DataFrame())


def test_missing_column(sample_data):
    data = sample_data.drop(columns=["distance_km"])

    with pytest.raises(ValueError):
        validate_data(data)


def test_negative_distance(sample_data):
    sample_data.loc[0, "distance_km"] = -1

    with pytest.raises(ValueError):
        validate_data(sample_data)


def test_zero_item_count(sample_data):
    sample_data.loc[0, "item_count"] = 0

    with pytest.raises(ValueError):
        validate_data(sample_data)


def test_invalid_date(sample_data):
    sample_data.loc[0, "order_date"] = "invalid-date"

    with pytest.raises(ValueError):
        validate_data(sample_data)


def test_infinite_value(sample_data):
    sample_data.loc[0, "distance_km"] = np.inf

    with pytest.raises(ValueError):
        validate_data(sample_data)


def test_nan_value(sample_data):
    sample_data.loc[0, "delivery_time"] = np.nan

    with pytest.raises(ValueError):
        validate_data(sample_data)


def test_feature_creation(sample_data):
    result = create_features(sample_data)

    assert "value_per_item" in result.columns
    assert "distance_squared" in result.columns
    assert "is_weekend" in result.columns
    assert "prep_traffic_interaction" in result.columns


def test_ratio_calculation(sample_data):
    result = create_features(sample_data)

    expected = (
        sample_data["order_value"] / sample_data["item_count"]
    )

    assert np.allclose(result["value_per_item"], expected)


def test_date_features(sample_data):
    result = create_features(sample_data)

    assert result["order_month"].between(1, 12).all()
    assert result["order_weekday"].between(0, 6).all()
    assert result["is_weekend"].isin([0, 1]).all()


def test_feature_lists():
    assert set(BASELINE_FEATURES).issubset(ENGINEERED_FEATURES)
    assert len(ENGINEERED_FEATURES) > len(BASELINE_FEATURES)


def test_model_comparison(sample_data):
    results = train_and_compare(sample_data)

    assert np.isfinite(results["baseline"]["r2"])
    assert np.isfinite(results["engineered"]["r2"])

    assert results["baseline"]["r2"] <= 1
    assert results["engineered"]["r2"] <= 1

    assert (
        results["engineered"]["feature_count"]
        > results["baseline"]["feature_count"]
    )


def test_model_invalid_test_size(sample_data):
    with pytest.raises(ValueError):
        train_and_compare(sample_data, test_size=0.8)


def test_model_invalid_test_size_type(sample_data):
    with pytest.raises(ValueError):
        train_and_compare(sample_data, test_size="invalid")
