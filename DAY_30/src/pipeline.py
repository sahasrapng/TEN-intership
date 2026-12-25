import json
import time
import tracemalloc
from pathlib import Path

import pandas as pd

from src.data_generator import generate_dirty_jobs
from src.cleaner import inspect_dataset, clean_dataset


def run_pipeline(config_path="config.json"):
    config_path = Path(config_path)

    if not config_path.exists():
        raise FileNotFoundError(
            f"Configuration not found: {config_path}"
        )

    with open(config_path, "r", encoding="utf-8") as file:
        config = json.load(file)

    record_count = int(config["record_count"])

    if record_count <= 0:
        raise ValueError("Invalid record count.")

    tracemalloc.start()
    start_time = time.perf_counter()

    try:
        # Generate dirty dataset.
        dirty_df = generate_dirty_jobs(
            record_count=record_count,
            seed=config["random_seed"],
            missing_ratio=config["missing_ratio"],
            duplicate_ratio=config["duplicate_ratio"]
        )

        raw_path = Path(config["raw_file"])
        raw_path.parent.mkdir(
            parents=True, exist_ok=True
        )

        dirty_df.to_csv(raw_path, index=False)

        # Inspect before cleaning.
        before_report = inspect_dataset(dirty_df)

        # Clean and fill missing values.
        clean_df = clean_dataset(
            dirty_df,
            config["fill_columns"]
        )

        # Inspect after cleaning.
        after_report = inspect_dataset(clean_df)

        # Save processed dataset.
        output_path = Path(config["output_file"])
        output_path.parent.mkdir(
            parents=True, exist_ok=True
        )

        clean_df.to_csv(output_path, index=False)

        elapsed_time = time.perf_counter() - start_time

        _, peak_memory = tracemalloc.get_traced_memory()

        performance = {
            "records_requested": record_count,
            "raw_records": len(dirty_df),
            "processed_records": len(clean_df),
            "execution_time_seconds": round(
                elapsed_time, 3
            ),
            "peak_traced_memory_mb": round(
                peak_memory / (1024 ** 2), 2
            ),
            "before_cleaning": before_report,
            "after_cleaning": after_report
        }

        report_path = Path(config["performance_file"])
        report_path.parent.mkdir(
            parents=True, exist_ok=True
        )

        with open(
            report_path, "w", encoding="utf-8"
        ) as file:
            json.dump(
                performance,
                file,
                indent=4,
                allow_nan=False
            )

        print("\nLEVEL 30 PIPELINE COMPLETED")
        print("-" * 40)
        print(f"Raw records: {len(dirty_df):,}")
        print(f"Processed records: {len(clean_df):,}")
        print(
            f"Execution time: {elapsed_time:.3f} seconds"
        )
        print(
            f"Peak traced memory: "
            f"{peak_memory / (1024 ** 2):.2f} MB"
        )
        print(f"Saved dataset: {output_path}")
        print(f"Saved report: {report_path}")

        return performance

    finally:
        tracemalloc.stop()
