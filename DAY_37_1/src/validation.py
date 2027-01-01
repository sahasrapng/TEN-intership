import json
from pathlib import Path


REQUIRED_CONFIG_KEYS = {
    "record_count",
    "random_seed",
    "output_file",
    "performance_file",
    "scrape_enabled",
    "scrape_url",
    "scrape_output_dir",
    "request_timeout",
    "max_scraped_rows",
    "user_agent",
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

    missing = REQUIRED_CONFIG_KEYS - config.keys()
    if missing:
        raise ValueError(f"Missing configuration keys: {sorted(missing)}")

    if (
        not isinstance(config["record_count"], int)
        or isinstance(config["record_count"], bool)
        or config["record_count"] <= 0
    ):
        raise ValueError("record_count must be a positive integer.")

    if (
        not isinstance(config["random_seed"], int)
        or isinstance(config["random_seed"], bool)
    ):
        raise ValueError("random_seed must be an integer.")

    if not isinstance(config["scrape_enabled"], bool):
        raise ValueError("scrape_enabled must be true or false.")

    if (
        not isinstance(config["request_timeout"], (int, float))
        or config["request_timeout"] <= 0
    ):
        raise ValueError("request_timeout must be positive.")

    if (
        not isinstance(config["max_scraped_rows"], int)
        or config["max_scraped_rows"] <= 0
    ):
        raise ValueError("max_scraped_rows must be a positive integer.")

    if not isinstance(config["scrape_url"], str):
        raise ValueError("scrape_url must be a string.")

    if not isinstance(config["user_agent"], str) or not config["user_agent"].strip():
        raise ValueError("user_agent cannot be empty.")

    for key in ("output_file", "performance_file", "scrape_output_dir"):
        if not isinstance(config[key], str) or not config[key].strip():
            raise ValueError(f"{key} must be a non-empty path string.")

    return True
