
"""One-command Personal Finance Tracker pipeline."""

import json
import time
from pathlib import Path

import pandas as pd

from src.data_generator import generate_data
from src.validation import validate_data
from src.feature_engineering import engineer_features
from src.modeling import train_and_compare
from src.performance import PerformanceTracker


ROOT = Path(__file__).resolve().parent


def load_config():
    config_path = ROOT / "config.json"

    with config_path.open("r", encoding="utf-8") as file:
        config = json.load(file)

    records = config.get("records")
    maximum = config.get("max_records", 1_000_000)

    if not isinstance(records, int) or not 100 <= records <= maximum:
        raise ValueError("Invalid records setting in config.json.")

    return config


def main():
    config = load_config()

    data_dir = ROOT / config["data_dir"]
    reports_dir = ROOT / config["output_dir"]

    data_dir.mkdir(parents=True, exist_ok=True)
    reports_dir.mkdir(parents=True, exist_ok=True)

    tracker = PerformanceTracker()

    print("Generating synthetic finance records...")
    start = time.perf_counter()

    data = generate_data(
        records=config["records"],
        random_seed=config["random_seed"]
    )

    tracker.record("generation_seconds", start)

    print("Validating data...")
    start = time.perf_counter()

    validate_data(data)

    tracker.record("validation_seconds", start)

    dataset_path = data_dir / config["dataset_file"]
    data.to_csv(dataset_path, index=False)

    print("Engineering helper variables...")
    start = time.perf_counter()

    engineered_data, base_features, engineered_features = (
        engineer_features(data)
    )

    tracker.record("feature_engineering_seconds", start)

    print("Training and comparing models...")
    start = time.perf_counter()

    metrics, predictions, _ = train_and_compare(
        engineered_data,
        base_features,
        engineered_features,
        test_size=config["test_size"]
    )

    tracker.record("model_training_seconds", start)

    metrics_path = reports_dir / config["metrics_file"]
    predictions_path = reports_dir / config["predictions_file"]

    with metrics_path.open("w", encoding="utf-8") as file:
        json.dump(metrics, file, indent=4)

    predictions.to_csv(predictions_path, index=False)

    memory_mb = (
        engineered_data.memory_usage(deep=True).sum()
        / (1024 ** 2)
    )

    tracker.finish(len(data), memory_mb)

    tracker.save(reports_dir / "performance.json")

    print("\n========== MODEL RESULTS ==========")
    print(f"Records processed: {metrics['records']:,}")
    print(f"Baseline R-squared: {metrics['baseline_r2']:.4f}")
    print(f"Engineered R-squared: {metrics['engineered_r2']:.4f}")
    print(f"R-squared improvement: {metrics['r2_improvement']:.4f}")
    print(f"Baseline MAE: {metrics['baseline_mae']:.2f}")
    print(f"Engineered MAE: {metrics['engineered_mae']:.2f}")
    print(f"Baseline RMSE: {metrics['baseline_rmse']:.2f}")
    print(f"Engineered RMSE: {metrics['engineered_rmse']:.2f}")

    print("\n========== PERFORMANCE ==========")
    for name, value in tracker.timings.items():
        print(f"{name}: {value}")

    print("\nPipeline completed successfully.")
    print(f"Dataset: {dataset_path}")
    print(f"Metrics: {metrics_path}")


if __name__ == "__main__":
    try:
        main()
    except (ValueError, TypeError, OSError, KeyError) as error:
        print(f"Pipeline failed: {error}")
        raise SystemExit(1)
