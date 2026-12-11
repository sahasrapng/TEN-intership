import json
import time
from pathlib import Path

from data_generator import generate_products
from feature_engineering import engineer_features
from model import train_and_compare


BASE_DIR = Path(__file__).resolve().parent


def load_settings():
    settings_path = BASE_DIR / "config" / "settings.json"

    with settings_path.open("r", encoding="utf-8") as file:
        settings = json.load(file)

    required = [
        "record_count",
        "random_seed",
        "test_size",
        "data_directory",
        "report_directory"
    ]

    for key in required:
        if key not in settings:
            raise ValueError(f"Missing setting: {key}")

    count = settings["record_count"]

    if not isinstance(count, int) or isinstance(count, bool) or count <= 0:
        raise ValueError("record_count must be a positive integer.")

    if not isinstance(settings["random_seed"], int):
        raise ValueError("random_seed must be an integer.")

    if not 0 < settings["test_size"] < 1:
        raise ValueError("test_size must be between 0 and 1.")

    for key in ["data_directory", "report_directory"]:
        path = Path(settings[key])

        if path.is_absolute() or ".." in path.parts:
            raise ValueError(f"Unsafe directory setting: {key}")

    return settings


def main():
    start_time = time.perf_counter()

    settings = load_settings()

    data_dir = BASE_DIR / settings["data_directory"]
    report_dir = BASE_DIR / settings["report_directory"]

    data_dir.mkdir(parents=True, exist_ok=True)
    report_dir.mkdir(parents=True, exist_ok=True)

    # Generate dataset
    generation_start = time.perf_counter()

    products = generate_products(
        settings["record_count"],
        settings["random_seed"]
    )

    generation_time = time.perf_counter() - generation_start

    # Engineer features
    engineering_start = time.perf_counter()

    engineered_data = engineer_features(products)

    engineering_time = time.perf_counter() - engineering_start

    # Save generated dataset
    output_csv = data_dir / "products_engineered.csv"

    engineered_data.to_csv(output_csv, index=False)

    # Train and compare models
    training_start = time.perf_counter()

    metrics = train_and_compare(
        engineered_data,
        settings["random_seed"],
        settings["test_size"]
    )

    training_time = time.perf_counter() - training_start

    total_time = time.perf_counter() - start_time

    report = {
        "project": "E-commerce Product Catalogue",
        "records_processed": len(engineered_data),
        "feature_count": len(engineered_data.columns),
        "baseline_model": metrics["baseline"],
        "engineered_model": metrics["engineered"],
        "r2_improvement": metrics["r2_improvement"],
        "execution_time_seconds": {
            "data_generation": round(generation_time, 4),
            "feature_engineering": round(engineering_time, 4),
            "model_training": round(training_time, 4),
            "total": round(total_time, 4)
        },
        "interpretation": (
            "Feature engineering improved R-squared."
            if metrics["r2_improvement"] > 0
            else "Feature engineering did not improve R-squared "
                 "on this test split."
        )
    }

    report_path = report_dir / "model_report.json"

    with report_path.open("w", encoding="utf-8") as file:
        json.dump(report, file, indent=4)

    print("\nPROJECT COMPLETED")
    print("-------------------------")
    print(f"Records processed: {len(engineered_data)}")
    print(f"Baseline R2: {metrics['baseline']['r2']:.4f}")
    print(f"Engineered R2: {metrics['engineered']['r2']:.4f}")
    print(f"R2 improvement: {metrics['r2_improvement']:.4f}")
    print(f"Total execution time: {total_time:.4f} seconds")
    print(f"CSV saved: {output_csv}")
    print(f"Report saved: {report_path}")


if __name__ == "__main__":
    try:
        main()
    except (ValueError, TypeError, OSError, KeyError) as error:
        print(f"Project failed: {error}")
        raise
