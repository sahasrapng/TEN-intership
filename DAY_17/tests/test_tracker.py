
import pandas as pd
import pytest

from data_processor import (
    generate_data,
    validate_data,
    analyze_data,
    process_deliveries
)


def test_generate_25000_records():
    df = generate_data(25000)
    assert len(df) == 25000


def test_generate_columns():
    df = generate_data(100)
    expected = {
        "order_id",
        "distance_km",
        "preparation_time",
        "delivery_time",
        "order_value",
        "customer_rating"
    }
    assert expected.issubset(df.columns)


def test_generate_invalid_count():
    with pytest.raises(ValueError):
        generate_data(0)


def test_generate_negative_count():
    with pytest.raises(ValueError):
        generate_data(-10)


def test_generate_non_integer_count():
    with pytest.raises(ValueError):
        generate_data(10.5)


def test_generate_bool_count():
    with pytest.raises(ValueError):
        generate_data(True)


def test_valid_data():
    df = generate_data(100)
    assert validate_data(df) is True


def test_empty_data():
    with pytest.raises(ValueError):
        validate_data(pd.DataFrame())


def test_missing_column():
    df = generate_data(10)
    df = df.drop(columns=["distance_km"])

    with pytest.raises(ValueError):
        validate_data(df)


def test_missing_values():
    df = generate_data(10)
    df.loc[0, "order_value"] = float("nan")

    with pytest.raises(ValueError):
        validate_data(df)


def test_duplicate_order_ids():
    df = generate_data(10)
    df.loc[1, "order_id"] = df.loc[0, "order_id"]

    with pytest.raises(ValueError):
        validate_data(df)


def test_invalid_rating():
    df = generate_data(10)
    df.loc[0, "customer_rating"] = 7

    with pytest.raises(ValueError):
        validate_data(df)


def test_negative_distance():
    df = generate_data(10)
    df.loc[0, "distance_km"] = -5

    with pytest.raises(ValueError):
        validate_data(df)


def test_infinite_delivery_time():
    df = generate_data(10)
    df.loc[0, "delivery_time"] = float("inf")

    with pytest.raises(ValueError):
        validate_data(df)


def test_non_numeric_column():
    df = generate_data(10)
    df["order_value"] = df["order_value"].astype(str)

    with pytest.raises(ValueError):
        validate_data(df)


def test_feature_engineering():
    df = generate_data(100)
    result, report = analyze_data(df)

    assert "total_order_time" in result.columns
    assert "delivery_speed" in result.columns
    assert "is_delayed" in result.columns
    assert "value_per_km" in result.columns


def test_clustering():
    df = generate_data(100)
    result, report = analyze_data(df, cluster_count=3)

    assert "delivery_cluster" in result.columns
    assert result["delivery_cluster"].nunique() <= 3


def test_invalid_cluster_count():
    df = generate_data(10)

    with pytest.raises(ValueError):
        analyze_data(df, cluster_count=0)


def test_cluster_count_too_large():
    df = generate_data(5)

    with pytest.raises(ValueError):
        analyze_data(df, cluster_count=6)


def test_invalid_delay_threshold():
    df = generate_data(10)

    with pytest.raises(ValueError):
        analyze_data(df, delay_threshold=-1)


def test_single_record_processing():
    df = generate_data(1)

    result, report = process_deliveries(
        df,
        cluster_count=1
    )

    assert len(result) == 1
    assert report["total_records"] == 1


def test_processing_report():
    df = generate_data(100)

    result, report = process_deliveries(df)

    assert report["total_records"] == 100
    assert report["processing_time_seconds"] >= 0
    assert report["records_per_second"] > 0


def test_deterministic_generation():
    first = generate_data(100, seed=42)
    second = generate_data(100, seed=42)

    pd.testing.assert_frame_equal(first, second)


def test_25000_record_processing():
    df = generate_data(25000)

    result, report = process_deliveries(df)

    assert len(result) == 25000
    assert report["total_records"] == 25000
    assert "delivery_cluster" in result.columns
