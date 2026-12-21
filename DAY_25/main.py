
"""Generate data and benchmark the Personal Finance Tracker."""

import json
from pathlib import Path

from src.data_generator import generate_transactions
from src.finance_tracker import load_config, run_benchmark

ROOT = Path(__file__).resolve().parent


def main():

    config = load_config(ROOT / "config.json")

    data_path = ROOT / config["data_file"]
    reports_path = ROOT / "reports"

    data_path.parent.mkdir(
        parents=True,
        exist_ok=True
    )

    reports_path.mkdir(
        parents=True,
        exist_ok=True
    )

    print("Generating financial transactions...")

    data = generate_transactions(
        config["records"],
        config["random_seed"]
    )

    data.to_csv(data_path, index=False)

    print(f"Generated {len(data):,} records.")

    print("Running performance benchmark...")

    report = run_benchmark(
        data,
        config["anomaly_contamination"]
    )

    report_path = reports_path / "performance.json"

    report_path.write_text(
        json.dumps(report, indent=4),
        encoding="utf-8"
    )

    print("\nPERFORMANCE REPORT")
    print("------------------")

    print(
        f"Records: {report['records_processed']:,}"
    )

    print(
        f"Validation: {report['validation_seconds']} seconds"
    )

    print(
        f"Analytics: {report['analytics_seconds']} seconds"
    )

    print(
        f"Anomaly detection: {report['anomaly_detection_seconds']} seconds"
    )

    print(
        f"Total execution: {report['total_seconds']} seconds"
    )

    print("\nReport saved:", report_path)


if __name__ == "__main__":
    main()
