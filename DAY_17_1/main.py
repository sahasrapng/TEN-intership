import json
import logging
import time
from pathlib import Path

from scraper import scrape_portals
from data_processor import process_data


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

        urls = config["target_urls"]
        allowed_hosts = config["allowed_hosts"]
        max_records = config["max_records"]
        timeout = config["request_timeout"]
        max_bytes = config["max_response_bytes"]
        cluster_count = config["cluster_count"]

        if not isinstance(urls, list) or not urls:
            raise ValueError("At least one target URL is required.")

        output_path = BASE_DIR / config["output_file"]
        report_path = BASE_DIR / config["report_file"]

        logger.info("Starting public portal scraping.")

        scraped_data, scraping_report = scrape_portals(
            urls=urls,
            allowed_hosts=allowed_hosts,
            max_records=max_records,
            timeout=timeout,
            max_bytes=max_bytes
        )

        if scraped_data.empty:
            raise ValueError(
                "No records were extracted. Check the target portals."
            )

        logger.info(
            "Extracted %s records.",
            len(scraped_data)
        )

        processed_data, processing_report = process_data(
            scraped_data,
            cluster_count=cluster_count
        )

        output_path.parent.mkdir(
            parents=True,
            exist_ok=True
        )

        report_path.parent.mkdir(
            parents=True,
            exist_ok=True
        )

        processed_data.to_csv(
            output_path,
            index=False
        )

        total_time = time.perf_counter() - application_start

        final_report = {
            "project": "Food Delivery Tracker",
            "target_record_limit": max_records,
            "actual_records_processed": len(processed_data),
            "scraping_report": scraping_report,
            "processing_report": processing_report,
            "total_execution_time_seconds": round(total_time, 4)
        }

        with report_path.open("w", encoding="utf-8") as file:
            json.dump(final_report, file, indent=4)

        logger.info("Execution completed successfully.")
        logger.info("Total execution time: %.4f seconds", total_time)

        print("\nFOOD DELIVERY TRACKER - SCRAPING REPORT")
        print("=" * 45)
        print(json.dumps(final_report, indent=4))

        print("\nCSV saved:", output_path)
        print("Report saved:", report_path)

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
