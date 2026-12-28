
import argparse
import json
import time
import tracemalloc
from pathlib import Path

from src.data_generator import generate_sales
from src.validation import validate_sales
from src.analysis import analyze_sales


def load_config(path):
    with open(path, "r", encoding="utf-8") as file:
        config = json.load(file)

    required = [
        "record_count",
        "random_seed",
        "output_file",
        "performance_file",
        "metrics_file",
        "min_records",
        "max_records"
    ]

    for key in required:
        if key not in config:
            raise ValueError(f"Missing configuration: {key}")

    count = config["record_count"]

    if isinstance(count, bool) or not isinstance(count, int):
        raise ValueError("record_count must be an integer")

    if not config["min_records"] <= count <= config["max_records"]:
        raise ValueError("Record count outside configured limits")

    return config


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--config", default="config.json")
    args = parser.parse_args()

    config = load_config(args.config)

    output_path = Path(config["output_file"])
    performance_path = Path(config["performance_file"])
    metrics_path = Path(config["metrics_file"])

    for path in [output_path, performance_path, metrics_path]:
        path.parent.mkdir(parents=True, exist_ok=True)

    tracemalloc.start()
    start = time.perf_counter()

    try:
        df = generate_sales(
            config["record_count"],
            config["random_seed"]
        )

        validate_sales(df)
        results = analyze_sales(df)

        df.to_csv(output_path, index=False)

        elapsed = time.perf_counter() - start
        _, peak_memory = tracemalloc.get_traced_memory()

        metrics = {
            "records_processed": len(df),
            "total_revenue": results["total_revenue"],
            "total_applications": results["total_applications"],
            "total_hires": results["total_hires"],
            "average_fee": results["average_fee"]
        }

        performance = {
            "records_processed": len(df),
            "execution_time_seconds": round(elapsed, 4),
            "peak_memory_mb": round(peak_memory / (1024 * 1024), 2)
        }

        metrics_path.write_text(
            json.dumps(metrics, indent=4),
            encoding="utf-8"
        )

        performance_path.write_text(
            json.dumps(performance, indent=4),
            encoding="utf-8"
        )

        print("Job Board sales analysis completed.")
        print(f"Records processed: {len(df)}")
        print(f"Execution time: {elapsed:.4f} seconds")
        print(f"Peak memory: {peak_memory / (1024 * 1024):.2f} MB")

    finally:
        tracemalloc.stop()


if __name__ == "__main__":
    main()
