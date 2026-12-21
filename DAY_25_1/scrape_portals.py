
"""Run the configured public portal scraper."""

import json
import logging
from pathlib import Path

import pandas as pd

from src.portal_scraper import scrape_public_tables


BASE_DIR = Path(__file__).resolve().parent

logging.basicConfig(
    level=logging.INFO,
    format="%(levelname)s: %(message)s",
)


def main():
    config_path = BASE_DIR / "config.json"

    with config_path.open("r", encoding="utf-8") as file:
        config = json.load(file)

    settings = config.get("scraper", {})

    urls = settings.get("target_urls", [])
    domains = settings.get("allowed_domains", [])

    if not urls:
        logging.warning(
            "No portal URLs configured. Update config.json before scraping."
        )
        return

    records, errors, elapsed = scrape_public_tables(
        urls=urls,
        allowed_domains=domains,
        max_records=settings.get("max_records", 65000),
        timeout=settings.get("timeout", 15),
        delay=settings.get("delay_seconds", 1),
        user_agent=settings.get(
            "user_agent",
            "PersonalFinanceResearchBot/1.0",
        ),
        respect_robots=settings.get("respect_robots", True),
    )

    output_path = BASE_DIR / settings.get(
        "output_file",
        "data/portal_tables.csv",
    )

    report_path = BASE_DIR / settings.get(
        "performance_file",
        "reports/scraper_performance.json",
    )

    output_path.parent.mkdir(parents=True, exist_ok=True)
    report_path.parent.mkdir(parents=True, exist_ok=True)

    if records:
        pd.DataFrame(records).to_csv(output_path, index=False)
        logging.info("Saved %s scraped records.", len(records))
    else:
        logging.warning("No table records were extracted.")

    report = {
        "records_scraped": len(records),
        "record_limit": settings.get("max_records", 65000),
        "elapsed_seconds": elapsed,
        "records_per_second": (
            round(len(records) / elapsed, 2)
            if elapsed > 0 else 0
        ),
        "pages_requested": len(urls),
        "pages_with_errors": len(errors),
        "errors": errors,
    }

    with report_path.open("w", encoding="utf-8") as file:
        json.dump(report, file, indent=4)

    logging.info("Scraping duration: %.4f seconds", elapsed)
    logging.info("Scraper report saved to %s", report_path)


if __name__ == "__main__":
    main()
