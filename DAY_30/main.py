import argparse

from src.pipeline import run_pipeline


def main():
    parser = argparse.ArgumentParser(
        description="Level 30 Job Board Data Pipeline"
    )

    parser.add_argument(
        "--config",
        default="config.json",
        help="Path to configuration JSON"
    )

    args = parser.parse_args()

    try:
        run_pipeline(args.config)

    except (ValueError, TypeError, FileNotFoundError) as error:
        print(f"Pipeline error: {error}")
        raise SystemExit(1)

    except Exception as error:
        print(f"Unexpected pipeline failure: {error}")
        raise SystemExit(1)


if __name__ == "__main__":
    main()
