import numpy as np
import pandas as pd
import pytest

from data_cleaner import (
    examine_data,
    calculate_statistics,
    detect_outliers,
    validate_values,
    fill_missing_values,
    clean_data,
    load_data
)


@pytest.fixture
def sample_data():
    return pd.DataFrame({
        "order_id": [1, 2, 3, 4, 5],
        "delivery_time_min": [20, np.nan, 40, 200, 30],
        "distance_km": [2, 4, np.nan, 100, 5],
        "order_value": [200, 300, np.nan, 5000, 400],
        "customer_rating": [4, np.nan, 5, 8, 3],
        "restaurant_prep_min": [10, 20, np.nan, 30, 15],
        "traffic_level": [
            "Low", "Medium", None, "High", "Low"
        ]
    })


def test_examine_data(sample_data):
    result = examine_data(sample_data)

    assert result["records"] == 5
    assert result["missing_values"]["distance_km"] == 1


def test_standard_deviation(sample_data):
    result = calculate_statistics(sample_data)

    assert result["delivery_time_min"]["standard_deviation"] > 0
    assert result["distance_km"]["mean"] > 0


def test_outlier_detection(sample_data):
    result = detect_outliers(sample_data)

    assert isinstance(result["order_value"], int)


def test_invalid_values_become_missing(sample_data):
    cleaned = validate_values(sample_data)

    assert pd.isna(cleaned.loc[3, "customer_rating"])
    assert pd.isna(cleaned.loc[3, "distance_km"])


def test_forward_fill():
    df = pd.DataFrame({"value": [10, np.nan, 30]})

    result = fill_missing_values(df, "forward")

    assert result["value"].tolist() == [10, 10, 30]


def test_backward_fill():
    df = pd.DataFrame({"value": [10, np.nan, 30]})

    result = fill_missing_values(df, "backward")

    assert result["value"].tolist() == [10, 30, 30]


def test_both_fill():
    df = pd.DataFrame({"value": [np.nan, 20, np.nan]})

    result = fill_missing_values(df, "both")

    assert result["value"].tolist() == [20, 20, 20]


def test_invalid_fill_method():
    df = pd.DataFrame({"value": [10, np.nan]})

    with pytest.raises(ValueError):
        fill_missing_values(df, "random")


def test_clean_data(sample_data):
    result, info = clean_data(sample_data)

    assert result.isna().sum().sum() == 0
    assert len(result) == 5
    assert info["missing_after_cleaning"] == 0


def test_empty_dataframe():
    df = pd.DataFrame()

    with pytest.raises(ValueError):
        clean_data(df)


def test_duplicate_order_ids(tmp_path):
    df = pd.DataFrame({
        "order_id": [1, 1],
        "delivery_time_min": [20, 30],
        "distance_km": [2, 3],
        "order_value": [200, 300],
        "customer_rating": [4, 5],
        "restaurant_prep_min": [10, 15],
        "traffic_level": ["Low", "High"]
    })

    path = tmp_path / "duplicate.csv"
    df.to_csv(path, index=False)

    with pytest.raises(ValueError):
        load_data(path)


def test_missing_required_column(tmp_path):
    path = tmp_path / "invalid.csv"

    pd.DataFrame({
        "order_id": [1],
        "delivery_time_min": [20]
    }).to_csv(path, index=False)

    with pytest.raises(ValueError):
        load_data(path)


def test_missing_file(tmp_path):
    with pytest.raises(FileNotFoundError):
        load_data(tmp_path / "missing.csv")
