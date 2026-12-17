
"""Student Attendance Portal - Level 22."""

import json
import time
from pathlib import Path

import pandas as pd

from src.data_generator import generate_dirty_data
from src.data_processor import (
    clean_attendance,
    save_outputs
)


def main():
    """Execute the complete attendance data pipeline."""

    total_start = time.perf_counter()

    config_path = Path("config.json")

    if not config_path.exists():
        raise FileNotFoundError("config.json was not found.")

    with open(config_path, "r", encoding="utf-8") as file:
        config = json.load(file)

    raw_path = Path(config["input_file"])
    raw_path.parent.mkdir(parents=True, exist_ok=True)

    print("=" * 55)
    print("STUDENT ATTENDANCE PORTAL - LEVEL 22")
    print("=" * 55)

    print("\nGenerating dirty attendance dataset...")

    generation_start = time.perf_counter()

    dirty_data = generate_dirty_data(config)

    dirty_data.to_csv(raw_path, index=False)

    generation_time = time.perf_counter() - generation_start

    print(f"Generated records: {len(dirty_data):,}")
    print(f"Generation time: {generation_time:.4f} seconds")

    print("\nAnalyzing dirty dataset...")

    print(
        dirty_data["attendance_percentage"]
        .describe()
    )

    print("\nCleaning attendance records...")

    cleaned_data, report = clean_attendance(
        dirty_data,
        config
    )

    save_outputs(cleaned_data, report, config)

    total_time = time.perf_counter() - total_start

    report["generation_time_seconds"] = round(
        generation_time, 4
    )

    report["total_execution_time_seconds"] = round(
        total_time, 4
    )

    report["target_records"] = config["total_records"]

    with open(
        config["performance_file"],
        "w",
        encoding="utf-8"
    ) as file:
        json.dump(report, file, indent=4)

    print("\n" + "=" * 55)
    print("DATA CLEANING RESULTS")
    print("=" * 55)

    print(f"Original records: {report['original_records']:,}")
    print(f"Cleaned records: {report['cleaned_records']:,}")
    print(f"Removed records: {report['removed_records']:,}")

    print("\nSTANDARD DEVIATION ANALYSIS")

    print(
        "Before cleaning:",
        report["standard_deviation_before"]
    )

    print(
        "After cleaning:",
        report["standard_deviation_after"]
    )

    print("\nMISSING VALUE ANALYSIS")

    print(
        "Before filling:",
        report["missing_values_before"]
    )

    print(
        "After filling:",
        report["missing_values_after"]
    )

    print("\nPERFORMANCE")

    print(
        "Processing time:",
        report["processing_time_seconds"],
        "seconds"
    )

    print(
        "Records per second:",
        report["records_per_second"]
    )

    print(
        "Total execution time:",
        report["total_execution_time_seconds"],
        "seconds"
    )

    print("\nSaved files:")
    print(config["output_file"])
    print(config["performance_file"])

    print("\nLevel 22 completed successfully!")


if __name__ == "__main__":
    main()
