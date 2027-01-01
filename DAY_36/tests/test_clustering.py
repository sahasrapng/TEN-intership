import numpy as np
import pandas as pd
import pytest

from src.data_generator import generate_customers
from src.preprocessing import prepare_features
from src.clustering import find_optimal_clusters


def test_preprocessing_shape():
    data = generate_customers(1000, 42)
    scaled, scaler = prepare_features(data)

    assert scaled.shape == (1000, 7)
    assert scaler is not None


def test_preprocessing_empty_data():
    with pytest.raises(ValueError):
        prepare_features(pd.DataFrame())


def test_preprocessing_missing_column():
    data = generate_customers(1000, 42)
    data = data.drop(columns=["average_spending"])

    with pytest.raises(ValueError):
        prepare_features(data)


def test_preprocessing_missing_values():
    data = generate_customers(1000, 42)
    data.loc[0, "average_spending"] = np.nan

    with pytest.raises(ValueError):
        prepare_features(data)


def test_clustering_results():
    data = generate_customers(1000, 42)
    scaled, _ = prepare_features(data)

    model, labels, scores = find_optimal_clusters(
        scaled,
        min_clusters=2,
        max_clusters=4,
        sample_size=500,
        random_seed=42,
        batch_size=256,
        max_iter=30,
        n_init=2
    )

    assert model is not None
    assert len(labels) == 1000
    assert len(scores) == 3
    assert scores["silhouette_score"].between(-1, 1).all()


def test_invalid_cluster_range():
    data = generate_customers(1000, 42)
    scaled, _ = prepare_features(data)

    with pytest.raises(ValueError):
        find_optimal_clusters(scaled, min_clusters=1, max_clusters=4)


def test_non_finite_clustering_data():
    data = np.array([[1, 2], [3, 4], [np.inf, 5]])

    with pytest.raises(ValueError):
        find_optimal_clusters(data, min_clusters=2, max_clusters=2)
