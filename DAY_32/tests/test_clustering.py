import json

import pandas as pd
import pytest

from src.data_generator import generate_customers
from src.validation import validate_customers
from src.clustering import run_clustering, save_metrics


def sample_data(count=1000):
    return generate_customers(count, random_seed=42)


def test_generate_100000_records():
    df = generate_customers(100000, 42)
    assert len(df) == 100000
    assert df["customer_id"].is_unique


def test_generator_is_reproducible():
    first = generate_customers(100, 42)
    second = generate_customers(100, 42)
    pd.testing.assert_frame_equal(first, second)


@pytest.mark.parametrize("count", [0, -1, 1.5, True])
def test_invalid_record_count(count):
    with pytest.raises(ValueError):
        generate_customers(count)


def test_validation_passes():
    assert validate_customers(sample_data())


def test_validation_rejects_duplicate_ids():
    df = sample_data()
    df.loc[1, "customer_id"] = df.loc[0, "customer_id"]

    with pytest.raises(ValueError, match="Duplicate"):
        validate_customers(df)


def test_validation_rejects_negative_applications():
    df = sample_data()
    df.loc[0, "applications"] = -1

    with pytest.raises(ValueError, match="negative"):
        validate_customers(df)


def test_validation_rejects_invalid_response_rate():
    df = sample_data()
    df.loc[0, "response_rate"] = 1.5

    with pytest.raises(ValueError, match="Response rate"):
        validate_customers(df)


def test_validation_rejects_missing_column():
    df = sample_data().drop(columns=["saved_jobs"])

    with pytest.raises(ValueError, match="Missing columns"):
        validate_customers(df)


def test_clustering_returns_valid_cluster_labels():
    result, metrics, values, labels = run_clustering(
        sample_data(),
        min_clusters=2,
        max_clusters=5,
        sample_size=500,
    )

    assert "cluster" in result.columns
    assert 2 <= result["cluster"].nunique() <= 5
    assert metrics["records_processed"] == 1000
    assert len(values) == 500
    assert len(labels) == 500


def test_clustering_finds_best_cluster_count():
    _, metrics, _, _ = run_clustering(
        sample_data(),
        min_clusters=2,
        max_clusters=5,
        sample_size=500,
    )

    assert metrics["best_cluster_count"] in range(2, 6)
    assert metrics["best_silhouette_score"] > -1


def test_clustering_rejects_too_few_records():
    with pytest.raises(ValueError):
        run_clustering(sample_data(2))


def test_clustering_rejects_invalid_cluster_range():
    with pytest.raises(ValueError):
        run_clustering(
            sample_data(),
            min_clusters=5,
            max_clusters=2,
        )


def test_clustering_rejects_missing_features():
    df = sample_data().drop(columns=["applications"])

    with pytest.raises(ValueError, match="Missing clustering features"):
        run_clustering(df)


def test_save_metrics(tmp_path):
    output = tmp_path / "metrics.json"
    save_metrics({"best_cluster_count": 3}, output)

    with output.open(encoding="utf-8") as file:
        saved = json.load(file)

    assert saved["best_cluster_count"] == 3
