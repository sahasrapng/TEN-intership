
import argparse
import json
import time
import tracemalloc
from pathlib import Path

from src.data_generator import generate_jobs
from src.validation import validate_jobs
from src.analysis import run_complete_analysis


def load_config(config_path):
    """Load and validate project configuration."""

    path = Path(config_path)

    if not path.exists():
        raise FileNotFoundError(
            f"Configuration file not found: {path}"
        )

    try:
        with open(path, "r", encoding="utf-8") as file:
            config = json.load(file)
    except json.JSONDecodeError as error:
        raise ValueError(
            f"Invalid JSON configuration: {error}"
        ) from error

    required_keys = [
        "record_count",
        "random_seed",
        "output_file",
        "report_directory",
        "performance_file",
        "salary_min",
        "salary_max",
        "significance_level"
    ]

    for key in required_keys:
        if key not in config:
            raise ValueError(
                f"Missing configuration setting: {key}"
            )

    if (
        not isinstance(config["record_count"], int)
        or isinstance(config["record_count"], bool)
        or config["record_count"] <= 0
    ):
        raise ValueError(
            "record_count must be a positive integer"
        )

    if (
        not isinstance(config["random_seed"], int)
        or isinstance(config["random_seed"], bool)
    ):
        raise ValueError(
            "random_seed must be an integer"
        )

    if (
        not isinstance(config["salary_min"], (int, float))
        or not isinstance(config["salary_max"], (int, float))
        or isinstance(config["salary_min"], bool)
        or isinstance(config["salary_max"], bool)
    ):
        raise ValueError("Salary limits must be numeric")

    if (
        config["salary_min"] <= 0
        or config["salary_max"] <= config["salary_min"]
    ):
        raise ValueError("Invalid salary limits")

    if not (
        isinstance(config["significance_level"], (int, float))
        and not isinstance(config["significance_level"], bool)
        and 0 < config["significance_level"] < 1
    ):
        raise ValueError(
            "Significance level must be between 0 and 1"
        )

    for key in [
        "output_file",
        "report_directory",
        "performance_file"
    ]:
        if not isinstance(config[key], str) or not config[key].strip():
            raise ValueError(
                f"{key} must be a non-empty path"
            )

    return config


def save_performance(performance, performance_path):
    """Save execution and memory measurements."""

    performance_path = Path(performance_path)
    performance_path.parent.mkdir(
        parents=True,
        exist_ok=True
    )

    with open(
        performance_path,
        "w",
        encoding="utf-8"
    ) as file:
        json.dump(performance, file, indent=4)


def main():
    parser = argparse.ArgumentParser(
        description=(
            "Job Board Platform - Level 31 "
            "Statistical Analysis"
        )
    )

    parser.add_argument(
        "--config",
        default="config.json",
        help="Path to configuration JSON file"
    )

    args = parser.parse_args()

    tracemalloc.start()
    start_time = time.perf_counter()

    config = None
    performance = {}

    try:
        print("=" * 55)
        print("JOB BOARD PLATFORM - LEVEL 31")
        print("=" * 55)

        # STEP 1: Load configuration
        print("\n[1/6] Loading configuration...")

        config = load_config(args.config)

        print(
            f"Target records: {config['record_count']:,}"
        )

        # STEP 2: Create directories
        print("\n[2/6] Preparing output directories...")

        output_path = Path(config["output_file"])
        report_directory = Path(
            config["report_directory"]
        )

        output_path.parent.mkdir(
            parents=True,
            exist_ok=True
        )

        report_directory.mkdir(
            parents=True,
            exist_ok=True
        )

        # STEP 3: Generate dataset
        print("\n[3/6] Generating job records...")

        df = generate_jobs(
            record_count=config["record_count"],
            random_seed=config["random_seed"],
            salary_min=config["salary_min"],
            salary_max=config["salary_max"]
        )

        print(
            f"Successfully generated {len(df):,} records."
        )

        # STEP 4: Validate and save dataset
        print("\n[4/6] Validating dataset...")

        validate_jobs(df)

        print("Dataset validation successful.")

        print("Saving dataset...")

        df.to_csv(
            output_path,
            index=False
        )

        print(f"Dataset saved: {output_path}")

        # STEP 5: Statistical analysis
        print("\n[5/6] Running statistical analysis...")

        report = run_complete_analysis(
            df,
            config
        )

        print("Statistical analysis completed.")

        # STEP 6: Performance measurements
        print("\n[6/6] Recording performance metrics...")

        elapsed_time = time.perf_counter() - start_time

        current_memory, peak_memory = (
            tracemalloc.get_traced_memory()
        )

        performance = {
            "project": "Job Board Platform",
            "level": 31,
            "records_processed": len(df),
            "execution_time_seconds": round(
                elapsed_time, 4
            ),
            "current_memory_mb": round(
                current_memory / (1024 * 1024), 2
            ),
            "peak_memory_mb": round(
                peak_memory / (1024 * 1024), 2
            ),
            "random_seed": config["random_seed"],
            "output_file": str(output_path),
            "analysis_status": "success"
        }

        save_performance(
            performance,
            config["performance_file"]
        )

        # Final summary
        print("\n" + "=" * 55)
        print("LEVEL 31 EXECUTION SUMMARY")
        print("=" * 55)

        print(
            f"Records processed: "
            f"{len(df):,}"
        )

        print(
            f"Execution time: "
            f"{elapsed_time:.2f} seconds"
        )

        print(
            f"Peak traced memory: "
            f"{performance['peak_memory_mb']} MB"
        )

        print("\nANOVA VERIFICATION RESULTS")
        print("-" * 55)

        for key in [
            "anova_by_job_type",
            "anova_by_experience"
        ]:
            result = report[key]

            print(
                f"\nGrouping variable: "
                f"{result['grouping_variable']}"
            )

            print(
                f"F-statistic: "
                f"{result['f_statistic']:.4f}"
            )

            print(
                f"P-value: "
                f"{result['p_value']:.6g}"
            )

            print(
                f"Conclusion: "
                f"{result['result']}"
            )

        print("\nSKEWNESS RESULTS")
        print("-" * 55)

        for category, result in (
            report["skewness_analysis"].items()
        ):
            print(
                f"{category}: "
                f"{result['interpretation']} "
                f"(skewness={result['skewness']:.3f})"
            )

        print("\nGENERATED OUTPUTS")
        print("-" * 55)

        print(f"Dataset: {output_path}")

        print(
            f"Reports: {report_directory}"
        )

        print(
            f"Performance: {config['performance_file']}"
        )

        print("\nLEVEL 31 COMPLETED SUCCESSFULLY!")

    except Exception as error:
        elapsed_time = time.perf_counter() - start_time

        print("\n" + "=" * 55)
        print("LEVEL 31 EXECUTION FAILED")
        print("=" * 55)

        print(f"Error: {error}")

        if config is not None:
            _, peak_memory = tracemalloc.get_traced_memory()

            performance = {
                "project": "Job Board Platform",
                "level": 31,
                "execution_time_seconds": round(
                    elapsed_time, 4
                ),
                "peak_memory_mb": round(
                    peak_memory / (1024 * 1024), 2
                ),
                "analysis_status": "failed",
                "error": str(error)
            }

            try:
                save_performance(
                    performance,
                    config["performance_file"]
                )
            except OSError as save_error:
                print(
                    f"Could not save failure report: "
                    f"{save_error}"
                )

        raise

    finally:
        if tracemalloc.is_tracing():
            tracemalloc.stop()


if __name__ == "__main__":
    main()
