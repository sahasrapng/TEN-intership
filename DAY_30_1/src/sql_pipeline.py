
import json
import time
from pathlib import Path

import pandas as pd

from src.data_generator import generate_data
from src.cleaner import clean_data


BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "data"


def run_pipeline(config_path=None):
    if config_path is None:
        config_path = BASE_DIR / "config.json"
    else:
        config_path = Path(config_path)

        if not config_path.is_absolute():
            config_path = BASE_DIR / config_path

    if not config_path.exists():
        raise FileNotFoundError(
            f"Configuration file not found: {config_path}"
        )

    with config_path.open("r", encoding="utf-8") as file:
        config = json.load(file)

    required = ["input_file", "output_file", "fill_method"]

    for key in required:
        if key not in config:
            raise ValueError(f"Missing configuration: {key}")

    DATA_DIR.mkdir(parents=True, exist_ok=True)

    start_time = time.perf_counter()

    input_path = DATA_DIR / config["input_file"]
    output_path = DATA_DIR / config["output_file"]

    if not input_path.exists():
        print("Generating job records...")

        generated_data = generate_data(config)
        generated_data.to_csv(input_path, index=False)

    print("Loading dataset...")
    data = pd.read_csv(input_path)

    if data.empty:
        raise ValueError("Input dataset is empty")

    print(f"Input records: {len(data):,}")

    print("Cleaning dataset...")

    cleaned_data = clean_data(
        data,
        fill_method=config["fill_method"]
    )

    if cleaned_data.empty:
        raise ValueError("Cleaned dataset is empty")

    output_path.parent.mkdir(parents=True, exist_ok=True)
    cleaned_data.to_csv(output_path, index=False)

    elapsed = time.perf_counter() - start_time

    report = {
        "input_records": len(data),
        "output_records": len(cleaned_data),
        "missing_values_before": int(
            data.isnull().sum().sum()
        ),
        "missing_values_after": int(
            cleaned_data.isnull().sum().sum()
        ),
        "duplicates_before": int(data.duplicated().sum()),
        "duplicates_after": int(
            cleaned_data.duplicated().sum()
        ),
        "execution_time_seconds": round(elapsed, 3),
        "output_file": str(output_path.relative_to(BASE_DIR))
    }

    report_path = DATA_DIR / "performance.json"

    with report_path.open("w", encoding="utf-8") as file:
        json.dump(report, file, indent=4)

    print("\nDATA CLEANING PIPELINE COMPLETED")
    print("=" * 40)
    print(f"Records processed: {len(data):,}")
    print(f"Records cleaned: {len(cleaned_data):,}")
    print(f"Missing values remaining: {report['missing_values_after']}")
    print(f"Execution time: {elapsed:.3f} seconds")
    print(f"Output: {output_path}")
    print(f"Report: {report_path}")

    return report
