import json
import time
from pathlib import Path
from data_generator import generate_sales
from dashboard_utils import validate_sales_data, monthly_sales
BASE_DIR = Path(__file__).resolve().parent
def load_settings():
    config_path = BASE_DIR / "config" / "settings.json"
    with config_path.open("r", encoding="utf-8") as file:
        settings = json.load(file)
    required = [
        "record_count",
        "random_seed",
        "start_date",
        "end_date",
        "data_directory",
        "report_directory"
    ]

    for key in required:
        if key not in settings:
            raise ValueError(f"Missing setting: {key}")

    if (
        not isinstance(settings["record_count"], int)
        or isinstance(settings["record_count"], bool)
        or settings["record_count"] <= 0
    ):
        raise ValueError("record_count must be a positive integer.")

    if not isinstance(settings["random_seed"], int):
        raise ValueError("random_seed must be an integer.")

    for key in ["data_directory", "report_directory"]:
        path = Path(settings[key])

        if path.is_absolute() or ".." in path.parts:
            raise ValueError(f"Unsafe path configured: {key}")

    return settings


def main():
    start = time.perf_counter()

    settings = load_settings()

    data_dir = BASE_DIR / settings["data_directory"]
    report_dir = BASE_DIR / settings["report_directory"]

    data_dir.mkdir(parents=True, exist_ok=True)
    report_dir.mkdir(parents=True, exist_ok=True)

    generation_start = time.perf_counter()

    data = generate_sales(
        count=settings["record_count"],
        seed=settings["random_seed"],
        start_date=settings["start_date"],
        end_date=settings["end_date"]
    )

    generation_time = time.perf_counter() - generation_start

    validation_start = time.perf_counter()

    data = validate_sales_data(data)
    monthly = monthly_sales(data)

    validation_time = time.perf_counter() - validation_start

    csv_path = data_dir / "historical_sales.csv"
    data.to_csv(csv_path, index=False)

    monthly_path = data_dir / "monthly_sales_summary.csv"
    monthly.to_csv(monthly_path, index=False)

    total_time = time.perf_counter() - start

    report = {
        "project": "E-commerce Historical Sales Dashboard",
        "records_processed": len(data),
        "monthly_periods": len(monthly),
        "date_range": {
            "start": str(data["transaction_date"].min().date()),
            "end": str(data["transaction_date"].max().date())
        },
        "total_revenue": round(float(data["revenue"].sum()), 2),
        "execution_time_seconds": {
            "data_generation": round(generation_time, 4),
            "validation_and_summary": round(validation_time, 4),
            "total": round(total_time, 4)
        }
    }

    report_path = report_dir / "performance_report.json"

    with report_path.open("w", encoding="utf-8") as file:
        json.dump(report, file, indent=4)

    print("\nSALES DASHBOARD DATA PREPARATION COMPLETED")
    print("------------------------------------------")
    print(f"Records processed: {len(data):,}")
    print(f"Monthly periods: {len(monthly)}")
    print(f"Total revenue: {data['revenue'].sum():,.2f}")
    print(f"Generation time: {generation_time:.4f} seconds")
    print(f"Validation time: {validation_time:.4f} seconds")
    print(f"Total execution time: {total_time:.4f} seconds")
    print(f"Sales CSV: {csv_path}")
    print(f"Monthly summary: {monthly_path}")
    print(f"Performance report: {report_path}")


if __name__ == "__main__":
    try:
        main()
    except (ValueError, TypeError, OSError, KeyError) as error:
        print(f"Project failed: {error}")
        raise
