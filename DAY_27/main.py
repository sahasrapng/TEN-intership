
"""Main Personal Finance Tracker pipeline."""

import json
from pathlib import Path

from src.data_generator import generate_finance_data
from src.validation import validate_finance_data
from src.statistical_analysis import (
    calculate_skewness,
    run_anova,
    create_plots
)
from src.performance import (
    Timer,
    dataframe_memory_mb,
    save_performance_report
)

ROOT = Path(__file__).resolve().parent


def load_config():

    config_path = ROOT / "config.json"

    try:
        config = json.loads(
            config_path.read_text(encoding="utf-8")
        )
    except (OSError, json.JSONDecodeError) as exc:
        raise RuntimeError(f"Cannot read config: {exc}") from exc

    records = config.get("records")

    if (
        not isinstance(records, int)
        or isinstance(records, bool)
        or not 1 <= records <= config.get("max_records", 1000000)
    ):
        raise ValueError("Invalid record count in config.json")

    return config


def run_pipeline():

    config = load_config()

    data_dir = ROOT / config["data_dir"]
    report_dir = ROOT / config["output_dir"]

    data_dir.mkdir(parents=True, exist_ok=True)
    report_dir.mkdir(parents=True, exist_ok=True)

    metrics = {
        "record_target": config["records"]
    }

    with Timer() as timer:
        df = generate_finance_data(
            config["records"],
            config["random_seed"]
        )

    metrics["generation_seconds"] = timer.elapsed

    with Timer() as timer:
        validate_finance_data(df)

    metrics["validation_seconds"] = timer.elapsed

    with Timer() as timer:

        skew_table = calculate_skewness(df)

        anova = run_anova(
            df,
            config["significance_level"]
        )

        plots = create_plots(
            df,
            report_dir,
            config["sample_size_for_plots"],
            config["random_seed"]
        )

    metrics["analysis_seconds"] = timer.elapsed

    with Timer() as timer:

        csv_path = data_dir / config["dataset_file"]
        df.to_csv(csv_path, index=False)

    metrics["csv_write_seconds"] = timer.elapsed

    metrics["total_seconds"] = round(
        metrics["generation_seconds"]
        + metrics["validation_seconds"]
        + metrics["analysis_seconds"]
        + metrics["csv_write_seconds"],
        4
    )

    metrics["records_processed"] = len(df)
    metrics["dataframe_memory_mb"] = dataframe_memory_mb(df)

    metrics["csv_path"] = str(csv_path.relative_to(ROOT))

    metrics["plot_files"] = [
        str(Path(p).relative_to(ROOT))
        for p in plots
    ]

    skew_table.to_csv(
        report_dir / "skewness.csv",
        index=False
    )

    (report_dir / "anova_results.json").write_text(
        json.dumps(anova, indent=2),
        encoding="utf-8"
    )

    save_performance_report(
        metrics,
        report_dir / config["performance_file"]
    )

    print("\nPERSONAL FINANCE TRACKER - LEVEL 27")

    print(f"\nRecords processed: {len(df):,}")

    print("\nSKEWNESS ANALYSIS")
    print(skew_table.to_string(index=False))

    print("\nANOVA RESULTS")
    print(json.dumps(anova, indent=2))

    print("\nPERFORMANCE")
    print(json.dumps(metrics, indent=2))

    print("\nPipeline completed successfully.")

    return {
        "data": df,
        "skewness": skew_table,
        "anova": anova,
        "metrics": metrics
    }


if __name__ == "__main__":
    run_pipeline()
