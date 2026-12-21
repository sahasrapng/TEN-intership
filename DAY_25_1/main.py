
"""Generate and benchmark the Personal Finance Tracker."""

import json
import logging
from pathlib import Path

from src.data_generator import generate_transactions
from src.finance_tracker import run_benchmark


BASE_DIR = Path(__file__).resolve().parent

logging.basicConfig(
    level=logging.INFO,
    format="%(levelname)s: %(message)s",
)


def main():
    config_path = BASE_DIR / "config.json"

    with config_path.open("r", encoding="utf-8") as file:
        config = json.load(file)

    data_path = BASE_DIR / config["data_file"]
    report_path = BASE_DIR / "reports" / "finance_performance.json"

    data_path.parent.mkdir(parents=True, exist_ok=True)
    report_path.parent.mkdir(parents=True, exist_ok=True)

    logging.info("Generating %s transactions...", config["records"])

    df = generate_transactions(
        records=config["records"],
        seed=config["random_seed"],
    )

    df.to_csv(data_path, index=False)

    logging.info("Saved transactions to %s", data_path)

    benchmark = run_benchmark(df)

    with report_path.open("w", encoding="utf-8") as file:
        json.dump(benchmark, file, indent=4)

    logging.info("Records processed: %s", benchmark["records_processed"])
    logging.info(
        "Execution time: %s seconds",
        benchmark["elapsed_seconds"],
    )
    logging.info(
        "Throughput: %s records/second",
        benchmark["records_per_second"],
    )
    logging.info("Performance report: %s", report_path)


if __name__ == "__main__":
    main()
