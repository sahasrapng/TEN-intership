import json
from pathlib import Path


def load_config(path="config.json"):
    config_path = Path(path)

    if not config_path.exists():
        raise FileNotFoundError(f"Configuration file not found: {path}")

    try:
        with config_path.open("r", encoding="utf-8") as file:
            config = json.load(file)
    except json.JSONDecodeError as exc:
        raise ValueError("Configuration file contains invalid JSON.") from exc

    required = [
        "record_count",
        "random_seed",
        "min_clusters",
        "max_clusters",
        "silhouette_sample_size",
        "batch_size",
        "max_iter",
        "n_init",
        "data_file",
        "cluster_file",
        "silhouette_file",
        "plot_file",
        "performance_file"
    ]

    missing = [key for key in required if key not in config]

    if missing:
        raise ValueError(f"Missing configuration keys: {missing}")

    if not isinstance(config["record_count"], int) or config["record_count"] < 100:
        raise ValueError("record_count must be an integer of at least 100.")

    if config["min_clusters"] < 2:
        raise ValueError("min_clusters must be at least 2.")

    if config["max_clusters"] <= config["min_clusters"]:
        raise ValueError("max_clusters must be greater than min_clusters.")

    if config["record_count"] <= config["max_clusters"]:
        raise ValueError("record_count must exceed max_clusters.")

    if config["silhouette_sample_size"] < 2:
        raise ValueError("silhouette_sample_size must be at least 2.")

    if config["batch_size"] < 1 or config["max_iter"] < 1:
        raise ValueError("batch_size and max_iter must be positive.")

    if config["n_init"] < 1:
        raise ValueError("n_init must be positive.")

    return config
