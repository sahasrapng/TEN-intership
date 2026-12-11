import pandas as pd
import pytest
from data_generator import generate_customers
from clustering import (
    validate_data,
    prepare_features,
    find_optimal_clusters,
    run_clustering
)
def test_generate_20000_customers():
    df = generate_customers(20000)
    assert len(df) == 20000
def test_generated_columns():
    df = generate_customers(100)
    expected = [
        "customer_id",
        "category",
        "purchase_frequency",
        "average_order_value",
        "total_spend",
        "days_since_last_purchase",
        "discount_usage_rate",
        "returns_rate",
        "average_rating"
    ]
    for column in expected:
        assert column in df.columns
def test_generated_data_has_no_missing_values():
    df = generate_customers(100)
    assert not df.isnull().any().any()
def test_validate_data():
    df = generate_customers(100)
    validated = validate_data(df.copy())
    assert len(validated) == 100
def test_empty_data():
    with pytest.raises(ValueError):
        validate_data(pd.DataFrame())
def test_missing_column():
    df = generate_customers(100).drop(columns=["average_rating"])
    with pytest.raises(ValueError):
        validate_data(df)
def test_duplicate_customer_ids():
    df = generate_customers(100)
    df.loc[1, "customer_id"] = df.loc[0, "customer_id"]
    with pytest.raises(ValueError):
        validate_data(df)
def test_negative_purchase_frequency():
    df = generate_customers(100)
    df.loc[0, "purchase_frequency"] = -5
    with pytest.raises(ValueError):
        validate_data(df)
def test_invalid_discount_rate():
    df = generate_customers(100)
    df.loc[0, "discount_usage_rate"] = 1.5
    with pytest.raises(ValueError):
        validate_data(df)
def test_invalid_rating():
    df = generate_customers(100)
    df.loc[0, "average_rating"] = 8
    with pytest.raises(ValueError):
        validate_data(df)
def test_prepare_features():
    df = generate_customers(100)
    features = prepare_features(df)
    assert "customer_id" not in features.columns
    assert len(features) == 100
def test_invalid_cluster_range():
    df = generate_customers(100)
    with pytest.raises(ValueError):
        run_clustering(
            df,
            min_clusters=1,
            max_clusters=3
        )
def test_clustering_outputs(tmp_path):
    df = generate_customers(200)
    clustered, report = run_clustering(
        df,
        min_clusters=2,
        max_clusters=4,
        sample_size=200,
        plot_directory=tmp_path
    )
    assert "cluster" in clustered.columns
    assert report["optimal_clusters"] in [2, 3, 4]
    assert "silhouette_scores" in report
    assert (tmp_path / "silhouette_scores.png").exists()
    assert (tmp_path / "cluster_silhouette.png").exists()
    assert (tmp_path / "customer_segments_pca.png").exists()
def test_insufficient_records():
    df = generate_customers(10)
    with pytest.raises(ValueError):
        find_optimal_clusters(
            df[[
                "purchase_frequency",
                "average_order_value"
            ]].values,
            min_clusters=2,
            max_clusters=10
        )
