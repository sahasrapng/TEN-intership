import json
import time
from pathlib import Path

from src.validation import load_config
from src.data_generator import generate_sales, save_sales
from src.analytics import calculate_kpis, validate_sales


def main():
    start = time.perf_counter()

    config = load_config()

    print("Generating event ticket booking sales data...")

    generation_start = time.perf_counter()

    data = generate_sales(
        record_count=config["record_count"],
        random_seed=config["random_seed"],
        start_date=config["start_date"],
        end_date=config["end_date"]
    )

    generation_time = time.perf_counter() - generation_start

    save_sales(data, config["output_file"])

    print("Validating sales records...")

    validation_start = time.perf_counter()
    validate_sales(data)
    validation_time = time.perf_counter() - validation_start

    kpis = calculate_kpis(data)

    total_time = time.perf_counter() - start

    performance = {
        "records_processed": len(data),
        "generation_seconds": round(generation_time, 4),
        "validation_seconds": round(validation_time, 4),
        "total_execution_seconds": round(total_time, 4),
        "total_revenue": kpis["total_revenue"],
        "tickets_sold": kpis["tickets_sold"],
        "average_booking_value": kpis["average_booking_value"]
    }

    report_path = Path(config["performance_file"])
    report_path.parent.mkdir(parents=True, exist_ok=True)

    with report_path.open("w", encoding="utf-8") as file:
        json.dump(performance, file, indent=4)

    print("\nDATA GENERATION COMPLETED")
    print("-------------------------")
    print(f"Records processed: {len(data):,}")
    print(f"Total revenue: {kpis['total_revenue']:,.2f}")
    print(f"Tickets sold: {kpis['tickets_sold']:,}")
    print(f"Generation time: {generation_time:.2f} seconds")
    print(f"Validation time: {validation_time:.2f} seconds")
    print(f"Total execution time: {total_time:.2f} seconds")
    print(f"Dataset: {config['output_file']}")
    print(f"Performance report: {config['performance_file']}")


if __name__ == "__main__":
    main()
