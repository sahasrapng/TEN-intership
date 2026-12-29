
import argparse
import json
import sys

from src.pipeline import run_pipeline


def main():
    parser = argparse.ArgumentParser(
        description="Event Ticket Booking Data Cleaning Pipeline"
    )

    parser.add_argument(
        "--config",
        default="config.json",
        help="Configuration JSON file"
    )

    args = parser.parse_args()

    try:
        with open(args.config, "r") as file:
            config = json.load(file)

        run_pipeline(config)

    except (OSError, ValueError, json.JSONDecodeError) as error:
        print(f"Pipeline failed: {error}", file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()
