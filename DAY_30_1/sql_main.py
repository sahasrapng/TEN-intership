
import argparse
import json
from pathlib import Path

from src.sql_pipeline import run_sql_pipeline


def load_config(config_path):
    path = Path(config_path)

    if not path.exists():
        raise FileNotFoundError(f"Configuration file not found: {path}")

    try:
        config = json.loads(path.read_text(encoding="utf-8"))
    except json.JSONDecodeError as exc:
        raise ValueError("Invalid JSON configuration file") from exc

    if not isinstance(config, dict):
        raise ValueError("Configuration must be a JSON object")

    return config


def main():
    parser = argparse.ArgumentParser(
        description="Job Board Platform SQL Join Benchmark"
    )

    parser.add_argument(
        "--config",
        default="sql_config.json",
        help="Path to SQL configuration file",
    )

    args = parser.parse_args()

    config = load_config(args.config)
    run_sql_pipeline(config)


if __name__ == "__main__":
    main()
