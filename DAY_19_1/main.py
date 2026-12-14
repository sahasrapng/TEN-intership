
import json
import time
from pathlib import Path

import pandas as pd

from generate_data import generate_data, save_data
from feature_engineering import create_features
from model import train_and_compare


BASE_DIR = Path(__file__).resolve().parent


def load_config():
    path = BASE_DIR / "config.json"

    if not path.exists():
        raise FileNotFoundError("config.json not found.")

    with path.open("r", encoding="utf-8") as file:
        config = json.load(file)

    count = config.get("record_count")
    test_size = config.get("test_size")
    random_seed = config.get("random_seed")

    if not isinstance(count, int) or isinstance(count, bool) or count < 100:
        raise ValueError("record_count must be an integer of at least 100.")

    if (
        not isinstance(test_size, (int, float))
        or isinstance(test_size, bool)
        or not 0.1 <= test_size <= 0.4
    ):
        raise ValueError("test_size must be between 0.1 and 0.4.")

    if not isinstance(random_seed, int) or isinstance(random_seed, bool):
        raise ValueError("random_seed must be an integer.")

    if not isinstance(config.get("input_file"), str) or not config["input_file"].strip():
        raise ValueError("input_file must be a non-empty path.")

    if not isinstance(config.get("output_dir"), str) or not config["output_dir"].strip():
        raise ValueError("output_dir must be a non-empty path.")

    return config


def save_report(results, timings, record_count, output_dir):
    output_dir.mkdir(parents=True, exist_ok=True)

    report_path = output_dir / "model_report.txt"

    with report_path.open("w", encoding="utf-8") as file:
        file.write("FOOD DELIVERY TRACKER - LEVEL 19_1\n")
        file.write("=" * 45 + "\n\n")

        file.write(f"Records processed: {record_count:,}\n\n")

        file.write("MODEL COMPARISON\n")
        file.write("-" * 25 + "\n")

        for model_name in ["baseline", "engineered"]:
            result = results[model_name]

            file.write(f"\n{model_name.upper()} MODEL\n")
            file.write(f"R-squared: {result['r2']:.6f}\n")
            file.write(f"MAE: {result['mae']:.4f}\n")
            file.write(f"Feature count: {result['feature_count']}\n")

        file.write(
            f"\nR2 improvement: {results['r2_improvement']:.6f}\n"
        )

        file.write(
            "Improvement in percentage points: "
            f"{results['improvement_percentage_points']:.4f}\n"
        )

        file.write("\nPERFORMANCE TIMINGS\n")
        file.write("-" * 25 + "\n")

        for name, duration in timings.items():
            file.write(f"{name}: {duration:.4f} seconds\n")

        file.write(
            f"Total measured time: {sum(timings.values()):.4f} seconds\n"
        )

    return report_path


def main():
    try:
        config = load_config()

        # Generate and save dataset
        start = time.perf_counter()

        data = generate_data(config)
        save_data(data, config)

        generation_time = time.perf_counter() - start

        # Load saved dataset
        input_path = BASE_DIR / config["input_file"]
        data = pd.read_csv(input_path)

        if len(data) != config["record_count"]:
            raise ValueError(
                "Dataset record count does not match configuration."
            )

        # Feature engineering
        start = time.perf_counter()

        featured_data = create_features(data)

        feature_time = time.perf_counter() - start

        # Model training and evaluation
        start = time.perf_counter()

        results = train_and_compare(
            data,
            test_size=config["test_size"],
            random_seed=config["random_seed"],
            featured_data=featured_data
        )

        model_time = time.perf_counter() - start

        timings = {
            "data_generation": generation_time,
            "feature_engineering": feature_time,
            "model_training_and_evaluation": model_time
        }

        # Save report
        report = save_report(
            results,
            timings,
            len(data),
            BASE_DIR / config["output_dir"]
        )

        print("\nFOOD DELIVERY TRACKER - LEVEL 19_1")
        print("=" * 45)

        print(f"Records processed: {len(data):,}")

        print("\nBASELINE MODEL")
        print(f"R²: {results['baseline']['r2']:.6f}")
        print(f"MAE: {results['baseline']['mae']:.4f}")

        print("\nENGINEERED MODEL")
        print(f"R²: {results['engineered']['r2']:.6f}")
        print(f"MAE: {results['engineered']['mae']:.4f}")

        print(
            "\nR² improvement: "
            f"{results['improvement_percentage_points']:.4f} "
            "percentage points"
        )

        print("\nPERFORMANCE")
        for name, duration in timings.items():
            print(f"{name}: {duration:.4f} seconds")

        print(f"Total: {sum(timings.values()):.4f} seconds")

        print(f"\nReport saved: {report.relative_to(BASE_DIR)}")

    except (ValueError, FileNotFoundError, OSError, KeyError) as error:
        print(f"Application error: {error}")
        raise


if __name__ == "__main__":
    main()
