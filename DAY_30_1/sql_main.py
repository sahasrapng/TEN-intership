import argparse
import sys
from src.sql_pipeline import run_sql_pipeline


def main():
    parser = argparse.ArgumentParser(
        description="Job Board Platform SQL Join Benchmark"
    )

    parser.add_argument(
        "--config",
        default="sql_config.json",
        help="Path to SQL configuration file"
    )

    args = parser.parse_args()

    try:
        run_sql_pipeline(args.config)

    except (ValueError, TypeError, FileNotFoundError) as error:
        print(f"Input error: {error}")
        sys.exit(1)

    except Exception as error:
        print(f"Pipeline failed: {error}")
        sys.exit(1)


if __name__ == "__main__":
    main()
