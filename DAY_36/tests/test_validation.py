import json
import pytest

from src.validation import load_config


def test_valid_config(tmp_path):
    config = {
        "record_count": 120000,
        "random_seed": 42,
        "min_clusters": 2,
        "max_clusters": 8,
        "silhouette_sample_size": 5000,
        "batch_size": 2048,
        "max_iter": 100,
        "n_init": 3,
        "data_file": "data.csv",
        "cluster_file": "clusters.csv",
        "silhouette_file": "scores.csv",
        "plot_file": "plot.png",
        "performance_file": "performance.json"
    }

    path = tmp_path / "config.json"
    path.write_text(json.dumps(config), encoding="utf-8")

    assert load_config(path)["record_count"] == 120000


def test_missing_config():
    with pytest.raises(FileNotFoundError):
        load_config("missing_config.json")


def test_invalid_json(tmp_path):
    path = tmp_path / "config.json"
    path.write_text("{invalid json", encoding="utf-8")

    with pytest.raises(ValueError):
        load_config(path)


def test_invalid_cluster_range(tmp_path):
    config = {
        "record_count": 120000,
        "random_seed": 42,
        "min_clusters": 5,
        "max_clusters": 3,
        "silhouette_sample_size": 5000,
        "batch_size": 2048,
        "max_iter": 100,
        "n_init": 3,
        "data_file": "data.csv",
        "cluster_file": "clusters.csv",
        "silhouette_file": "scores.csv",
        "plot_file": "plot.png",
        "performance_file": "performance.json"
    }

    path = tmp_path / "config.json"
    path.write_text(json.dumps(config), encoding="utf-8")

    with pytest.raises(ValueError):
        load_config(path)
