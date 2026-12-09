import json
import time
from pathlib import Path

import pandas as pd

from config import BASE_DIR, load_settings
from data_cleaner import generate_dirty_dataset, clean_dataset


def main():
    start_time = time.perf_counter()

    settings = load_settings()

    input_path = BASE_DIR / settings["input_file"]
    output_path = BASE_DIR / settings["output_file"]
    report_path = BASE_DIR / settings["report_file"]

    input_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    report_path.parent.mkdir(parents=True, exist_ok=True)

    if input_path.exists():
        df = pd.read_csv(input_path)
        print("Loaded existing dirty dataset.")
    else:
        df = generate_dirty_dataset(
            settings["max_records"],
            settings["random_seed"]
        )
        df.to_csv(input_path, index=False)
        print("Generated a sample dirty dataset.")

    cleaned_df, report = clean_dataset(
        df,
        settings["max_records"]
    )

    cleaned_df.to_csv(output_path, index=False)

    elapsed = time.perf_counter() - start_time

    report["execution_time_seconds"] = round(elapsed, 4)
    report["record_limit"] = settings["max_records"]
    report["fill_strategy"] = "Forward fill followed by backward fill"

    with open(report_path, "w", encoding="utf-8") as file:
        json.dump(report, file, indent=4)

    print("\nDAY 14 - DATA CLEANING RESULTS")
    print("--------------------------------")
    print(f"Records processed: {len(cleaned_df)}")
    print(f"Missing values before: {report['missing_values_before_fill']}")
    print(f"Missing values after: {report['missing_values_after_fill']}")
    print(f"Duplicates removed: {report['duplicates_removed']}")
    print(f"Execution time: {elapsed:.4f} seconds")
    print(f"Cleaned file: {output_path}")
    print(f"Performance report: {report_path}")


if __name__ == "__main__":
    try:
        main()
    except (ValueError, OSError, pd.errors.ParserError) as error:
        print(f"Data cleaning error: {error}")
        raise SystemExit(1)
