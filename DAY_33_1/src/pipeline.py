
import json
import time
import tracemalloc
from pathlib import Path

import pandas as pd
from scipy.stats import describe

from src.scraper import scrape_tables
from src.data_generator import generate_bookings
from src.validation import validate_bookings


def run_pipeline(config):
    start = time.perf_counter()
    tracemalloc.start()

    try:
        record_count = config["record_count"]

        scraped = scrape_tables(
            config["target_urls"],
            timeout=config["request_timeout"],
            delay=config["request_delay_seconds"],
            user_agent=config["user_agent"]
        )

        bookings = generate_bookings(
            record_count,
            config["random_seed"]
        )

        validate_bookings(bookings)

        output_path = Path(config["output_file"])
        scraped_path = Path(config["scraped_file"])
        performance_path = Path(config["performance_file"])
        metrics_path = Path(config["metrics_file"])

        for path in [
            output_path, scraped_path,
            performance_path, metrics_path
        ]:
            path.parent.mkdir(parents=True, exist_ok=True)

        bookings.to_csv(output_path, index=False)
        scraped.to_csv(scraped_path, index=False)

        revenue_stats = describe(bookings["revenue"])

        elapsed = time.perf_counter() - start
        _, peak_memory = tracemalloc.get_traced_memory()

        metrics = {
            "records_processed": len(bookings),
            "scraped_table_rows": len(scraped),
            "synthetic_records": int(
                (bookings["record_origin"] == "synthetic").sum()
            ),
            "total_revenue": round(
                float(bookings["revenue"].sum()), 2
            ),
            "average_ticket_price": round(
                float(bookings["ticket_price"].mean()), 2
            ),
            "revenue_mean": float(revenue_stats.mean),
            "revenue_variance": float(revenue_stats.variance)
        }

        performance = {
            "records_processed": len(bookings),
            "scraped_rows": len(scraped),
            "execution_time_seconds": round(elapsed, 4),
            "peak_memory_mb": round(
                peak_memory / (1024 * 1024), 2
            )
        }

        metrics_path.write_text(
            json.dumps(metrics, indent=4),
            encoding="utf-8"
        )

        performance_path.write_text(
            json.dumps(performance, indent=4),
            encoding="utf-8"
        )

        print("Event Ticket Booking pipeline completed.")
        print(f"Records processed: {len(bookings):,}")
        print(f"Scraped table rows: {len(scraped):,}")
        print(f"Execution time: {elapsed:.4f} seconds")
        print(
            f"Peak memory: {peak_memory / (1024 * 1024):.2f} MB"
        )

        return metrics, performance

    finally:
        tracemalloc.stop()
