
import argparse
import json
import time
import tracemalloc
from pathlib import Path

from src.data_generator import generate_jobs
from src.validation import validate_jobs
from src.analysis import run_complete_analysis


def load_config(config_path):
    path = Path(config_path)

    if not path.exists():
        raise FileNotFoundError(
            f"Configuration file not found: {path}"
        )

    with open(path, encoding="utf-8") as file:
        config = json.load(file)

    required = [
        "record_count",
        "random_seed",
        "output_file",
        "report_directory",
        "performance_file",
        "significance_level"
    ]

    for key in required:
        if key not in config:
            raise ValueError(
                f"Missing configuration setting: {key}"
            )

    if (
        not isinstance(config["record_count"], int)
        or isinstance(config["record_count"], bool)
        or config["record_count"] <= 0
    ):
        raise ValueError("Invalid record_count")

    if not 0 < config["significance_level"] < 1:
        raise ValueError("Invalid significance_level")

    return config


def main():
    parser = argparse.ArgumentParser(
        description="Job Board Level 31 Statistical Analysis"
    )

    parser.add_argument(
        "--config",
        default="config.json"
    )

    args = parser.parse_args()

    config = load_config(args.config)

    output_path = Path(config["output_file"])
    output_path.parent.mkdir(parents=True, exist_ok=True)

    performance_path = Path(config["performance_file"])
    performance_path.parent.mkdir(
        parents=True,
        exist_ok=True
    )

    tracemalloc.start()
    start_time = time.perf_counter()

    try:
        print("Generating job records...")

        df = generate_jobs(
            config["record_count"],
            config["random_seed"]
        )

        print("Validating dataset...")
        validate_jobs(df)

        print("Saving dataset...")
        df.to_csv(output_path, index=False)

        print("Running statistical analysis...")
        report = run_complete_analysis(df, config)

        elapsed = time.perf_counter() - start_time

        _, peak_memory = tracemalloc.get_traced_memory()

        performance = {
            "records_processed": len(df),
            "execution_time_seconds": round(elapsed, 4),
            "peak_traced_memory_mb": round(
                peak_memory / (1024 * 1024), 2
            ),
            "output_file": str(output_path),
            "analysis_status": "success"
        }

        with open(
            performance_path,
            "w",
            encoding="utf-8"
        ) as file:
            json.dump(performance, file, indent=4)

        print("\nANALYSIS COMPLETED")
        print("------------------")
        print(f"Records: {len(df):,}")
        print(f"Execution time: {elapsed:.2f} seconds")
        print(
            f"Peak traced memory: "
            f"{performance['peak_traced_memory_mb']} MB"
        )

        print("\nANOVA RESULTS")

        for key in [
            "anova_by_job_type",
            "anova_by_experience"
        ]:
            result = report[key]
            print(f"\n{result['grouping_variable']}")
            print(f"F-statistic: {result['f_statistic']:.4f}")
            print(f"P-value: {result['p_value']:.6g}")
            print(f"Conclusion: {result['result']}")

        print("\nReports saved successfully.")

    except Exception as error:
        print(f"Pipeline failed: {error}")
        raise

    finally:
        tracemalloc.stop()


if __name__ == "__main__":
    main()
