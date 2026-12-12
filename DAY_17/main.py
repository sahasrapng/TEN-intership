import json
import logging
import time
from pathlib import Path

from data_processor import generate_data, process_deliveries


BASE_DIR = Path(__file__).resolve().parent
CONFIG_PATH = BASE_DIR / "config" / "config.json"

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s"
)

logger = logging.getLogger(__name__)


def main():
    application_start = time.perf_counter()

    try:
        if not CONFIG_PATH.is_file():
            raise FileNotFoundError("Configuration file not found.")

        with CONFIG_PATH.open("r", encoding="utf-8") as file:
            config = json.load(file)

        record_count = config["record_count"]
        seed = config["random_seed"]
        cluster_count = config["cluster_count"]
        delay_threshold = config["delay_threshold"]

        output_path = BASE_DIR / config["output_file"]
        report_path = BASE_DIR / config["report_file"]

        logger.info("Generating %s records.", record_count)

        df = generate_data(
            record_count=record_count,
            seed=seed
        )

        logger.info("Processing delivery records.")

        processed, report = process_deliveries(
            df,
            delay_threshold=delay_threshold,
            cluster_count=cluster_count
        )

        output_path.parent.mkdir(parents=True, exist_ok=True)
        report_path.parent.mkdir(parents=True, exist_ok=True)

        processed.to_csv(output_path, index=False)

        total_time = time.perf_counter() - application_start

        report["total_execution_time_seconds"] = round(total_time, 4)
        report["overall_records_per_second"] = round(
            len(processed) / total_time, 2
        ) if total_time > 0 else None

        with report_path.open("w", encoding="utf-8") as file:
            json.dump(report, file, indent=4)

        logger.info("Application completed successfully.")
        logger.info("Records processed: %s", len(processed))
        logger.info("Analysis time: %s seconds",
                    report["processing_time_seconds"])
        logger.info("Total execution time: %s seconds",
                    report["total_execution_time_seconds"])

        print("\nFOOD DELIVERY TRACKER REPORT")
        print("=" * 40)

        for key, value in report.items():
            print(f"{key}: {value}")

        print("\nOutput:", output_path)
        print("Performance report:", report_path)

    except (
        ValueError,
        TypeError,
        KeyError,
        OSError,
        json.JSONDecodeError
    ) as error:
        logger.error("Application error: %s", error)
        raise SystemExit(1) from error


if __name__ == "__main__":
    main()
