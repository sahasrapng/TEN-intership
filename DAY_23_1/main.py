
"""Student Attendance Portal - Level 23.1."""

import json
import logging
import time

from pathlib import Path

from src.data_generator import generate_attendance
from src.feature_engineering import (
    validate_data,
    engineer_features
)
from src.model_trainer import train_model


BASE_DIR = Path(__file__).resolve().parent


def load_config():

    path = BASE_DIR / "config" / "settings.json"

    if not path.exists():
        raise FileNotFoundError("Configuration file not found.")

    with path.open(encoding="utf-8") as file:
        config = json.load(file)

    required = [
        "total_students",
        "attendance_days",
        "expected_records",
        "historical_days",
        "prediction_days",
        "input_file",
        "feature_file",
        "test_size",
        "random_seed",
        "n_estimators",
        "max_depth",
        "comparison_file",
        "importance_file",
        "model_file",
        "performance_file"
    ]

    missing = [key for key in required if key not in config]

    if missing:
        raise ValueError(f"Missing configuration: {missing}")

    expected = (
        int(config["total_students"])
        * int(config["attendance_days"])
    )

    if expected != int(config["expected_records"]):
        raise ValueError("Expected record count mismatch.")

    if (
        int(config["historical_days"])
        + int(config["prediction_days"])
        != int(config["attendance_days"])
    ):
        raise ValueError("Historical and prediction days must equal total days.")

    if not 0 < float(config["test_size"]) < 1:
        raise ValueError("Test size must be between 0 and 1.")

    return config


def main():

    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s | %(levelname)s | %(message)s"
    )

    start = time.perf_counter()

    try:

        config = load_config()

        logging.info("Starting Level 23.1 Attendance Portal")

        # Step 1: Generate records.
        dataframe = generate_attendance(config)

        logging.info("Generated %s records", len(dataframe))

        if len(dataframe) != config["expected_records"]:
            raise ValueError("55,000 record validation failed.")

        # Step 2: Validate records.
        dataframe = validate_data(dataframe)

        logging.info("Data validation successful.")

        # Step 3: Engineer helper variables.
        features = engineer_features(dataframe, config)

        logging.info("Engineered %s features for %s students.",
                     len(features.columns),
                     len(features))

        # Step 4: Train and compare models.
        results = train_model(features, config)

        # Step 5: Record performance.
        elapsed = time.perf_counter() - start

        performance = {
            "project": "Student Attendance Portal",
            "level": 23.1,
            "records_processed": int(len(dataframe)),
            "students_processed": int(len(features)),
            "execution_time_seconds": round(elapsed, 4),
            "records_per_second": round(
                len(dataframe) / elapsed, 2
            ) if elapsed > 0 else None,
            "baseline_r2": results["baseline_model"]["r2_score"],
            "engineered_r2": results["engineered_model"]["r2_score"],
            "r2_improvement": results["r2_improvement"],
            "status": "Success"
        }

        output = Path(config["performance_file"])
        output.parent.mkdir(parents=True, exist_ok=True)

        with output.open("w", encoding="utf-8") as file:
            json.dump(performance, file, indent=4)

        logging.info("Baseline R2: %.4f",
                     performance["baseline_r2"])

        logging.info("Engineered R2: %.4f",
                     performance["engineered_r2"])

        logging.info("R2 improvement: %.4f",
                     performance["r2_improvement"])

        logging.info("Execution time: %.4f seconds", elapsed)

        logging.info("Pipeline completed successfully.")

    except Exception:

        logging.exception("Pipeline execution failed.")
        raise


if __name__ == "__main__":
    main()
