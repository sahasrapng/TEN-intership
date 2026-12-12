import pandas as pd
import pytest
from data_processor import (
    validate_data,
    clean_data,
    analyze_data,
    process_data
)


def sample_data():
    return pd.DataFrame({
        "restaurant": ["A", "B", "C", "D", "E"],
        "delivery_time": ["20", "30", "40", "50", "60"],
        "order_value": ["200", "300", "400", "500", "600"],
        "distance": ["2", "3", "4", "5", "6"]
    })


def test_valid_dataframe():
    assert validate_data(sample_data()) is True


def test_empty_dataframe():
    with pytest.raises(ValueError):
        validate_data(pd.DataFrame())


def test_invalid_input_type():
    with pytest.raises(TypeError):
        validate_data("invalid")


def test_clean_data():
    result, numeric_columns = clean_data(sample_data())

    assert len(result) == 5
    assert "delivery_time" in numeric_columns


def test_missing_numeric_values():
    df = sample_data()
    df.loc[0, "delivery_time"] = None

    result, numeric_columns = clean_data(df)

    assert result["delivery_time"].isnull().sum() == 0


def test_duplicate_rows():
    df = pd.concat(
        [sample_data(), sample_data().iloc[[0]]],
        ignore_index=True
    )

    result, numeric_columns = clean_data(df)

    assert len(result) == 5


def test_analysis_statistics():
    result, report = analyze_data(sample_data())

    assert "delivery_time" in report["statistics"]
    assert report["total_records"] == 5


def test_clustering():
    result, report = analyze_data(
        sample_data(),
        cluster_count=3
    )

    assert "delivery_cluster" in result.columns


def test_single_record():
    df = pd.DataFrame({
        "restaurant": ["A"],
        "delivery_time": [20],
        "order_value": [200]
    })

    result, report = analyze_data(df)

    assert len(result) == 1
    assert "cluster_note" in report


def test_constant_columns():
    df = pd.DataFrame({
        "restaurant": ["A", "B", "C"],
        "delivery_time": [20, 20, 20],
        "order_value": [100, 100, 100]
    })

    result, report = analyze_data(df)

    assert report["total_records"] == 3
    assert "cluster_note" in report


def test_25000_records():
    df = pd.DataFrame({
        "restaurant": [f"Restaurant {i}" for i in range(25000)],
        "delivery_time": range(10, 25010),
        "order_value": range(100, 25100),
        "distance": range(1, 25001)
    })

    result, report = process_data(df)

    assert len(result) == 25000
    assert report["total_records"] == 25000
    assert report["processing_time_seconds"] >= 0


def test_performance_report():
    result, report = process_data(sample_data())

    assert "processing_time_seconds" in report
    assert report["records_per_second"] > 0
