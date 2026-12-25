
import argparse
from pathlib import Path

from src.sql_pipeline import run_sql_pipeline


def main():
    parser = argparse.ArgumentParser(
        description="Run the Job Board SQL pipeline."
    )

    parser.add_argument(
        "--config",
        default="sql_config.json",
        help="Path to SQL configuration file."
    )

    args = parser.parse_args()

    config_path = Path(args.config)

    if not config_path.exists():
        raise FileNotFoundError(
            f"Configuration file not found: {config_path}"
        )

    run_sql_pipeline(str(config_path))


if __name__ == "__main__":
    main()
