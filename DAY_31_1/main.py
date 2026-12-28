import argparse
import json
import time
import tracemalloc
from pathlib import Path

from src.data_generator import generate_jobs
from src.feature_engineering import engineer_features
from src.model import evaluate_model, save_metrics
from src.validation import validate_jobs


def load_config(path):
    config_path = Path(path)

    if not config_path.is_file():
        raise FileNotFoundError(f"Config file not found: {path}")

    with config_path.open("r", encoding="utf-8") as file:
        config = json.load(file)

    required = {
        "record_count",
        "random_seed",
        "output_file",
        "report_directory",
        "performance_file",
        "metrics_file",
        "test_size",
    }

    missing = required - set(config)

    if missing:
        raise ValueError(f"Missing config keys: {sorted(missing)}")

    count = config["record_count"]

    if isinstance(count, bool) or not isinstance(count, int) or count <= 0:
        raise ValueError("record_count must be a positive integer")

    if isinstance(config["random_seed"], bool) or not isinstance(
        config["random_seed"], int
    ):
        raise ValueError("random_seed must be an integer")

    if not isinstance(config["test_size"], (int, float)):
        raise ValueError("test_size must be numeric")

    if not 0 < config["test_size"] < 1:
        raise ValueError("test_size must be between 0 and 1")

    for key in ["output_file", "report_directory", "performance_file", "metrics_file"]:
        if not isinstance(config[key], str) or not config[key].strip():
            raise ValueError(f"{key} must be a non-empty path")

    return config


def main():
    parser = argparse.ArgumentParser(
        description="Job Board Feature Engineering and Regression Pipeline"
    )
    parser.add_argument("--config", default="config.json")
    args = parser.parse_args()

    config = load_config(args.config)

    Path(config["report_directory"]).mkdir(parents=True, exist_ok=True)
    Path(config["output_file"]).parent.mkdir(parents=True, exist_ok=True)

    start_time = time.perf_counter()
    tracemalloc.start()

    try:
        print(f"Generating {config['record_count']:,} synthetic job records...")

        jobs = generate_jobs(
            config["record_count"],
            config["random_seed"],
        )

        validate_jobs(jobs)

        engineered = engineer_features(jobs)
        validate_jobs(engineered[jobs.columns])

        engineered.to_csv(config["output_file"], index=False)

        print("Comparing baseline and engineered-feature models...")

        metrics = evaluate_model(
            engineered,
            test_size=config["test_size"],
            random_seed=config["random_seed"],
        )

        save_metrics(metrics, config["metrics_file"])

        elapsed = time.perf_counter() - start_time
        current_memory, peak_memory = tracemalloc.get_traced_memory()

        performance = {
            "records_processed": len(engineered),
            "execution_time_seconds": round(elapsed, 3),
            "current_memory_mb": round(current_memory / (1024 ** 2), 2),
            "peak_memory_mb": round(peak_memory / (1024 ** 2), 2),
            "status": "success",
        }

        with open(config["performance_file"], "w", encoding="utf-8") as file:
            json.dump(performance, file, indent=4)

        print("\nMODEL RESULTS")
        print(json.dumps(metrics, indent=4))

        print("\nPERFORMANCE")
        print(json.dumps(performance, indent=4))

    except Exception as error:
        print(f"Pipeline failed: {error}")
        raise

    finally:
        if tracemalloc.is_tracing():
            tracemalloc.stop()


if __name__ == "__main__":
    main()
