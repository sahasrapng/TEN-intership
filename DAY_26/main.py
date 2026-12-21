import json
import time
from pathlib import Path

from src.data_generator import generate_dirty_transactions
from src.data_cleaner import (
    inspect_dataset,
    clean_transactions,
    save_report
)


BASE_DIR = Path(__file__).resolve().parent


def main():
    config_path = BASE_DIR / "config.json"

    with config_path.open("r", encoding="utf-8") as file:
        config = json.load(file)

    records = config.get("records", 70000)

    if not isinstance(records, int) or isinstance(records, bool) or records < 100:
        raise ValueError("Invalid records configuration")

    data_path = BASE_DIR / config["data_file"]
    cleaned_path = BASE_DIR / config["cleaned_file"]
    report_path = BASE_DIR / config["report_file"]

    data_path.parent.mkdir(parents=True, exist_ok=True)
    cleaned_path.parent.mkdir(parents=True, exist_ok=True)

    print("\nPERSONAL FINANCE TRACKER - LEVEL 26")
    print("=" * 50)

    pipeline_start = time.perf_counter()

    print(f"\nGenerating {records:,} dirty transactions...")

    dirty_df = generate_dirty_transactions(
        records=records,
        seed=config["random_seed"]
    )

    dirty_df.to_csv(data_path, index=False)

    print(f"Generated records: {len(dirty_df):,}")

    print("\nExamining dirty dataset...")

    inspection = inspect_dataset(dirty_df)

    print(f"Missing values: {sum(inspection['missing_values'].values()):,}")
    print(f"Duplicate rows: {inspection['duplicate_rows']:,}")
    print(f"Invalid amounts: {inspection['invalid_amounts']:,}")

    print("\nCleaning transactions...")

    cleaned_df, report = clean_transactions(
        dirty_df,
        fill_method=config["fill_method"],
        threshold=config["outlier_std_threshold"]
    )

    cleaned_df.to_csv(cleaned_path, index=False)

    report["dataset_inspection"] = inspection
    report["total_pipeline_time_seconds"] = round(
        time.perf_counter() - pipeline_start, 4
    )

    save_report(report, report_path)

    print("\nCLEANING COMPLETED")
    print("=" * 50)
    print(f"Input rows: {report['input_rows']:,}")
    print(f"Cleaned rows: {report['output_rows']:,}")
    print(f"Removed rows: {report['rows_removed']:,}")
    print(f"Outliers detected: {report['outliers_detected']:,}")

    print(
        "Cleaning time:",
        report["processing_time_seconds"],
        "seconds"
    )

    print(
        "Processing speed:",
        report["records_per_second"],
        "records/second"
    )

    print(
        "Total pipeline time:",
        report["total_pipeline_time_seconds"],
        "seconds"
    )

    print(f"\nCleaned dataset: {cleaned_path}")
    print(f"Performance report: {report_path}")


if __name__ == "__main__":
    main()
