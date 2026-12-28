import argparse
import json
import time
import tracemalloc
from pathlib import Path

from src.data_generator import generate_customers
from src.validation import validate_customers
from src.clustering import run_clustering, save_plots, save_metrics


def load_config(path):
    config_path = Path(path)

    if not config_path.is_file():
        raise FileNotFoundError(f"Config file not found: {path}")

    with config_path.open("r", encoding="utf-8") as file:
        config = json.load(file)

    required = [
        "record_count",
        "random_seed",
        "output_file",
        "report_directory",
        "performance_file",
        "metrics_file",
        "silhouette_plot",
        "score_plot",
        "min_clusters",
        "max_clusters",
        "silhouette_sample_size",
    ]

    missing = [key for key in required if key not in config]

    if missing:
        raise ValueError(f"Missing config settings: {missing}")

    for key in [
        "record_count",
        "random_seed",
        "min_clusters",
        "max_clusters",
        "silhouette_sample_size",
    ]:
        value = config[key]
        if isinstance(value, bool) or not isinstance(value, int):
            raise ValueError(f"{key} must be an integer")

    if config["record_count"] <= 0:
        raise ValueError("record_count must be positive")

    if config["min_clusters"] < 2:
        raise ValueError("min_clusters must be at least 2")

    if config["max_clusters"] < config["min_clusters"]:
        raise ValueError("max_clusters must be >= min_clusters")

    if config["max_clusters"] >= config["record_count"]:
        raise ValueError("max_clusters must be smaller than record_count")

    if config["silhouette_sample_size"] < 3:
        raise ValueError("silhouette_sample_size must be at least 3")

    for key in [
        "output_file",
        "report_directory",
        "performance_file",
        "metrics_file",
        "silhouette_plot",
        "score_plot",
    ]:
        if not isinstance(config[key], str) or not config[key].strip():
            raise ValueError(f"{key} must be a non-empty path")

    return config


def main():
    parser = argparse.ArgumentParser(
        description="Job Board Customer Segmentation"
    )
    parser.add_argument("--config", default="config.json")
    args = parser.parse_args()

    config = load_config(args.config)

    for key in [
        "output_file",
        "report_directory",
        "performance_file",
        "metrics_file",
        "silhouette_plot",
        "score_plot",
    ]:
        Path(config[key]).parent.mkdir(parents=True, exist_ok=True)

    start = time.perf_counter()
    tracemalloc.start()

    try:
        print(f"Generating {config['record_count']:,} customer records...")

        customers = generate_customers(
            config["record_count"],
            config["random_seed"],
        )
        validate_customers(customers)

        print("Finding the best cluster count using silhouette analysis...")

        segmented, metrics, sample_values, sample_labels = run_clustering(
            customers,
            min_clusters=config["min_clusters"],
            max_clusters=config["max_clusters"],
            sample_size=config["silhouette_sample_size"],
            random_seed=config["random_seed"],
        )

        segmented.to_csv(config["output_file"], index=False)

        save_plots(
            metrics["silhouette_scores"],
            sample_values,
            sample_labels,
            config["silhouette_plot"],
            config["score_plot"],
        )

        save_metrics(metrics, config["metrics_file"])

        elapsed = time.perf_counter() - start
        current_memory, peak_memory = tracemalloc.get_traced_memory()

        performance = {
            "records_processed": len(segmented),
            "execution_time_seconds": round(elapsed, 3),
            "current_memory_mb": round(current_memory / (1024 ** 2), 2),
            "peak_memory_mb": round(peak_memory / (1024 ** 2), 2),
            "status": "success",
        }

        with open(
            config["performance_file"], "w", encoding="utf-8"
        ) as file:
            json.dump(performance, file, indent=4)

        print("\nCLUSTERING RESULTS")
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
