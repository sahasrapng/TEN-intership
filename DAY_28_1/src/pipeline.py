import json
import time
from pathlib import Path

import pandas as pd

from src.data_generator import generate_sales_data, save_sales_data
from src.validation import validate_sales_data


BASE_DIR = Path(__file__).resolve().parent.parent


def load_config(config_path=None):
    path = Path(config_path) if config_path else BASE_DIR / "config.json"

    with path.open("r", encoding="utf-8") as file:
        config = json.load(file)

    if not isinstance(config.get("records"), int) or config["records"] <= 0:
        raise ValueError("Config records must be a positive integer")

    return config


def run_pipeline(config_path=None):
    """Generate, validate, save and time the sales dataset."""
    start = time.perf_counter()
    config = load_config(config_path)

    data_dir = BASE_DIR / config["data_dir"]
    output_dir = BASE_DIR / config["output_dir"]

    data_dir.mkdir(parents=True, exist_ok=True)
    output_dir.mkdir(parents=True, exist_ok=True)

    data = generate_sales_data(
        records=config["records"],
        random_state=config["random_state"],
        start_date=config["start_date"],
        end_date=config["end_date"],
    )

    validate_sales_data(data)

    data_path = data_dir / config["data_file"]
    save_sales_data(data, str(data_path))

    runtime = round(time.perf_counter() - start, 4)

    metrics = {
        "records_processed": len(data),
        "total_sales": round(float(data["amount"].sum()), 2),
        "average_transaction": round(float(data["amount"].mean()), 2),
        "runtime_seconds": runtime,
    }

    metrics_path = output_dir / config["metrics_file"]
    with metrics_path.open("w", encoding="utf-8") as file:
        json.dump(metrics, file, indent=4)

    return data, metrics
