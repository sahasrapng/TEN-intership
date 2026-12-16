
import time
import logging

from config import N_RECORDS, OUTPUT_DIR
from data_generator import generate_sales_data
from sales_analysis import prepare_sales_data, calculate_kpis


logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


def main():
    start = time.perf_counter()

    try:
        logger.info("Generating %s records", N_RECORDS)

        df = generate_sales_data(N_RECORDS)
        generation_time = time.perf_counter()

        prepared = prepare_sales_data(df)
        processing_time = time.perf_counter()

        kpis = calculate_kpis(prepared)
        end = time.perf_counter()

        total_time = end - start

        OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

        report = (
            "FOOD DELIVERY TRACKER - LEVEL 20\n"
            "Performance Benchmark\n"
            "================================\n"
            f"Records processed: {len(df):,}\n"
            f"Data generation time: "
            f"{generation_time - start:.4f} seconds\n"
            f"Data preparation time: "
            f"{processing_time - generation_time:.4f} seconds\n"
            f"KPI calculation time: "
            f"{end - processing_time:.4f} seconds\n"
            f"Total execution time: {total_time:.4f} seconds\n"
            f"Total revenue: {kpis['total_revenue']:.2f}\n"
        )

        report_path = OUTPUT_DIR / "performance.txt"
        report_path.write_text(report, encoding="utf-8")

        logger.info("\n%s", report)

    except (ValueError, TypeError, OSError) as error:
        logger.error("Benchmark failed: %s", error)
        raise


if __name__ == "__main__":
    main()
