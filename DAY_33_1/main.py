
import argparse
import json
from pathlib import Path

from src.pipeline import run_pipeline


def load_config(config_path):
    path = Path(config_path)

    if not path.is_file():
        raise FileNotFoundError(f"Config file not found: {path}")

    with path.open("r", encoding="utf-8") as file:
        config = json.load(file)

    required = [
        "record_count",
        "random_seed",
        "target_urls",
        "request_timeout",
        "request_delay_seconds",
        "user_agent",
        "output_file",
        "scraped_file",
        "performance_file",
        "metrics_file",
        "min_records",
        "max_records"
    ]

    for key in required:
        if key not in config:
            raise ValueError(f"Missing config setting: {key}")

    count = config["record_count"]

    if isinstance(count, bool) or not isinstance(count, int):
        raise ValueError("record_count must be an integer")

    if not config["min_records"] <= count <= config["max_records"]:
        raise ValueError("record_count is outside allowed limits")

    if not isinstance(config["target_urls"], list):
        raise ValueError("target_urls must be a list")

    if config["request_timeout"] <= 0:
        raise ValueError("request_timeout must be positive")

    if config["request_delay_seconds"] < 0:
        raise ValueError("request_delay_seconds cannot be negative")

    if not config["user_agent"].strip():
        raise ValueError("user_agent cannot be empty")

    return config


def main():
    parser = argparse.ArgumentParser(
        description="Event Ticket Booking data pipeline"
    )
    parser.add_argument(
        "--config",
        default="config.json",
        help="Path to JSON configuration"
    )
    args = parser.parse_args()

    config = load_config(args.config)
    run_pipeline(config)


if __name__ == "__main__":
    main()
