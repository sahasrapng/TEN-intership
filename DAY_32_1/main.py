
import argparse
import json
import time
import tracemalloc
from pathlib import Path

import pandas as pd

from src.data_generator import generate_bookings
from src.validation import validate_config, validate_bookings
from src.model import (
    statistical_analysis,
    train_booking_model,
    save_model,
    save_metrics
)


PROJECT_DIR = Path(__file__).resolve().parent


def load_config(config_path):
    path = Path(config_path)

    if not path.is_absolute():
        path = PROJECT_DIR / path

    with open(path, "r", encoding="utf-8") as file:
        config = json.load(file)

    validate_config(config)
    return config


def run(config):
    start_time = time.perf_counter()
    tracemalloc.start()

    try:
        print("Generating event booking records...")

        bookings = generate_bookings(
            config["record_count"],
            config["random_seed"]
        )

        validate_bookings(bookings)

        output_file = PROJECT_DIR / config["output_file"]
        output_file.parent.mkdir(parents=True, exist_ok=True)

        bookings.to_csv(output_file, index=False)

        print(f"Generated {len(bookings):,} booking records.")

        statistical_path = PROJECT_DIR / config["statistical_file"]

        statistical_analysis(bookings, statistical_path)

        print("Training booking prediction model...")

        model, metrics = train_booking_model(
            bookings,
            config["test_size"],
            config["random_seed"]
        )

        save_model(model, PROJECT_DIR / config["model_file"])
        save_metrics(metrics, PROJECT_DIR / config["metrics_file"])

        elapsed = time.perf_counter() - start_time
        current_memory, peak_memory = tracemalloc.get_traced_memory()

        performance = {
            "records_processed": len(bookings),
            "execution_time_seconds": round(elapsed, 3),
            "current_memory_mb": round(current_memory / (1024 ** 2), 2),
            "peak_memory_mb": round(peak_memory / (1024 ** 2), 2)
        }

        performance_path = PROJECT_DIR / config["performance_file"]
        performance_path.parent.mkdir(parents=True, exist_ok=True)

        with open(performance_path, "w", encoding="utf-8") as file:
            json.dump(performance, file, indent=4)

        print("\nProject completed successfully.")
        print(f"Records processed: {len(bookings):,}")
        print(f"Execution time: {elapsed:.3f} seconds")
        print(f"Peak memory: {performance['peak_memory_mb']} MB")
        print(f"Model accuracy: {metrics['accuracy']}")

        return performance, metrics

    finally:
        if tracemalloc.is_tracing():
            tracemalloc.stop()


def main():
    parser = argparse.ArgumentParser(
        description="Event Ticket Booking analysis pipeline"
    )
    parser.add_argument("--config", default="config.json")
    args = parser.parse_args()

    try:
        config = load_config(args.config)
        run(config)
    except (ValueError, OSError, KeyError, json.JSONDecodeError) as error:
        raise SystemExit(f"Project failed: {error}") from error


if __name__ == "__main__":
    main()
