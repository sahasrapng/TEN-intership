import json
from pathlib import Path
from datetime import date


REQUIRED_KEYS = {
    "record_count",
    "movie_count",
    "user_count",
    "random_seed",
    "start_date",
    "end_date",
    "movies_file",
    "ratings_file",
    "performance_file"
}


def load_config(path="config.json"):
    config_path = Path(path)

    if not config_path.exists():
        raise FileNotFoundError(f"Configuration file not found: {path}")

    try:
        with config_path.open("r", encoding="utf-8") as file:
            config = json.load(file)
    except json.JSONDecodeError as exc:
        raise ValueError("Configuration file contains invalid JSON.") from exc

    validate_config(config)
    return config


def validate_config(config):
    if not isinstance(config, dict):
        raise ValueError("Configuration must be a JSON object.")

    missing = REQUIRED_KEYS - config.keys()
    if missing:
        raise ValueError(f"Missing configuration keys: {sorted(missing)}")

    for key in ("record_count", "movie_count", "user_count"):
        value = config[key]
        if isinstance(value, bool) or not isinstance(value, int) or value <= 0:
            raise ValueError(f"{key} must be a positive integer.")

    if config["movie_count"] > config["record_count"]:
        raise ValueError("movie_count cannot exceed record_count.")

    if (
        isinstance(config["random_seed"], bool)
        or not isinstance(config["random_seed"], int)
    ):
        raise ValueError("random_seed must be an integer.")

    try:
        start = date.fromisoformat(config["start_date"])
        end = date.fromisoformat(config["end_date"])
    except (TypeError, ValueError) as exc:
        raise ValueError("Dates must use YYYY-MM-DD format.") from exc

    if start > end:
        raise ValueError("start_date must be on or before end_date.")

    for key in ("movies_file", "ratings_file", "performance_file"):
        if not isinstance(config[key], str) or not config[key].strip():
            raise ValueError(f"{key} must be a non-empty path.")

    return True
