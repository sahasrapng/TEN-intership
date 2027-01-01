import json
from pathlib import Path


def load_config(path="config.json"):
    config_path = Path(path)

    if not config_path.is_file():
        raise FileNotFoundError(f"Config not found: {path}")

    with config_path.open("r", encoding="utf-8") as file:
        config = json.load(file)

    required = [
        "record_count",
        "random_seed",
        "test_size",
        "output_file",
        "performance_file",
        "model_report",
        "model_file",
        "target_column"
    ]

    for key in required:
        if key not in config:
            raise ValueError(f"Missing configuration: {key}")

    if not isinstance(config["record_count"], int):
        raise ValueError("Record count must be an integer")

    if config["record_count"] <= 0:
        raise ValueError("Record count must be positive")

    if not 0 < config["test_size"] < 1:
        raise ValueError("test_size must be between 0 and 1")

    return config
