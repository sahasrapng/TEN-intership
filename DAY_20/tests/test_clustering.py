
import numpy as np
import pandas as pd
import pytest

from data_generator import generate_customer_data
from clustering import (
    validate_data,
    engineer_features,
    find_optimal_clusters,
    run_clustering
)

import config


@pytest.fixture
def sample_data():
    return generate_customer_data(200)


def test_generate_40000_records():
    df = generate_customer_data(40000)
    assert len(df) == 40000


def test_generate_invalid_record_count():
    with pytest.raises(ValueError):
        generate_customer_data(5)


def test_data_validation(sample_data):
    assert validate_data(sample_data) is True


def test_empty_dataset():
    with pytest.raises(ValueError):
        validate_data(pd.DataFrame())


def test_missing_columns(sample_data):
    sample_data = sample_data.drop(columns=["customer_rating"])

    with pytest.raises(ValueError):
        validate_data(sample_data)


def test_duplicate_customer_ids(sample_data):
    sample_data.loc[1, "customer_id"] = sample_data.loc[0, "customer_id"]

    with pytest.raises(ValueError):
        validate_data(sample_data)


def test_invalid_rating(sample_data):
    sample_data.loc[0, "customer_rating"] = 8

    with pytest.raises(ValueError):
        validate_data(sample_data)


def test_negative_order_count(sample_data):
    sample_data.loc[0, "order_count"] = -1

    with pytest.raises(ValueError):
        validate_data(sample_data)


def test_missing_values(sample_data):
    sample_data.loc[0, "total_spend"] = np.nan

    with pytest.raises(ValueError):
        validate_data(sample_data)


def test_infinite_values(sample_data):
    sample_data.loc[0, "total_spend"] = np.inf

    with pytest.raises(ValueError):
        validate_data(sample_data)


def test_feature_engineering(sample_data):
    features = engineer_features(sample_data)

    assert "average_spend_per_order" in features.columns
    assert "spending_per_active_day" in features.columns
    assert features.shape[0] == len(sample_data)
    assert np.isfinite(features.to_numpy()).all()


def test_invalid_cluster_range():
    with pytest.raises(ValueError):
        find_optimal_clusters(
            np.random.rand(100, 3),
            min_clusters=5,
            max_clusters=2
        )


def test_cluster_selection():
    rng = np.random.default_rng(42)

    data = np.vstack([
        rng.normal(0, 0.3, (100, 3)),
        rng.normal(5, 0.3, (100, 3)),
        rng.normal(10, 0.3, (100, 3))
    ])

    best_k, scores, sample, random_state = find_optimal_clusters(
        data,
        min_clusters=2,
        max_clusters=4,
        sample_size=200
    )

    assert best_k in [2, 3, 4]
    assert len(scores) == 3
    assert scores["silhouette_score"].between(-1, 1).all()


def test_small_dataset_clustering(sample_data, tmp_path):
    best_k, scores, summary = run_clustering(
        sample_data,
        tmp_path,
        config
    )

    assert best_k >= 2
    assert not scores.empty
    assert not summary.empty

    assert (tmp_path / "customer_segments.csv").exists()
    assert (tmp_path / "cluster_summary.csv").exists()
    assert (tmp_path / "silhouette_scores.csv").exists()
    assert (tmp_path / "silhouette_plot.png").exists()


def test_duplicate_column_values(sample_data):
    sample_data["order_count"] = 0

    with pytest.raises(ValueError):
        validate_data(sample_data)
