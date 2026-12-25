
import json
import time
from pathlib import Path

import pandas as pd

from src.data_generator import generate_data
from src.cleaner import clean_data


BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "data"


def run_pipeline(config_path=None):
    config_path = Path(config_path or BASE_DIR / "config.json")

    if not config_path.is_absolute():
        config_path = BASE_DIR / config_path

    if not config_path.exists():
        raise FileNotFoundError(f"Config not found: {config_path}")

    with config_path.open("r", encoding="utf-8") as file:
        config = json.load(file)

    DATA_DIR.mkdir(parents=True, exist_ok=True)

    start = time.perf_counter()

    input_path = DATA_DIR / config["input_file"]
    output_path = DATA_DIR / config["output_file"]

    if not input_path.exists():
        generated = generate_data(config)
        generated.to_csv(input_path, index=False)

    data = pd.read_csv(input_path)

    if data.empty:
        raise ValueError("Input dataset is empty")

    cleaned = clean_data(data, config["fill_method"])

    output_path.parent.mkdir(parents=True, exist_ok=True)
    cleaned.to_csv(output_path, index=False)

    report = {
        "input_records": len(data),
        "output_records": len(cleaned),
        "missing_values_before": int(data.isnull().sum().sum()),
        "missing_values_after": int(cleaned.isnull().sum().sum()),
        "execution_time_seconds": round(
            time.perf_counter() - start, 3
        )
    }

    with (DATA_DIR / "performance.json").open("w") as file:
        json.dump(report, file, indent=4)

    print("DATA CLEANING PIPELINE COMPLETED")
    print(f"Records processed: {len(cleaned):,}")
    print(f"Execution time: {report['execution_time_seconds']} seconds")

    return report
