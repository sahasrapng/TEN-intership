import json
from pathlib import Path


def load_config(path="config.json"):
    path = Path(path)

    if not path.exists():
        raise FileNotFoundError(f"Config file not found: {path}")

    try:
        with path.open("r", encoding="utf-8") as file:
            config = json.load(file)
    except json.JSONDecodeError as exc:
        raise ValueError("Invalid JSON configuration.") from exc

    required = [
        "record_count",
        "random_seed",
        "start_date",
        "end_date",
        "output_file",
        "performance_file"
    ]

    missing = [key for key in required if key not in config]

    if missing:
        raise ValueError(f"Missing configuration fields: {missing}")

    if (
        not isinstance(config["record_count"], int)
        or isinstance(config["record_count"], bool)
        or config["record_count"] < 1
    ):
        raise ValueError("record_count must be a positive integer.")

    if not isinstance(config["random_seed"], int):
        raise ValueError("random_seed must be an integer.")

    try:
        from datetime import date

        start = date.fromisoformat(config["start_date"])
        end = date.fromisoformat(config["end_date"])
    except (TypeError, ValueError) as exc:
        raise ValueError("Dates must use YYYY-MM-DD format.") from exc

    if start > end:
        raise ValueError("start_date must not be after end_date.")

    return config
