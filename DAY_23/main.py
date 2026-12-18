
"""Student Attendance Portal - Level 23 main application."""

import json
import logging
import time
from pathlib import Path

from src.data_generator import generate_attendance
from src.data_processor import (
    process_attendance,
    generate_student_summary
)
from src.statistical_analysis import perform_analysis


BASE_DIR = Path(__file__).resolve().parent
CONFIG_PATH = BASE_DIR / "config" / "settings.json"


def load_config():

    if not CONFIG_PATH.exists():
        raise FileNotFoundError(
            f"Configuration file not found: {CONFIG_PATH}"
        )

    with CONFIG_PATH.open(encoding="utf-8") as file:
        config = json.load(file)

    required = [
        "total_students",
        "attendance_days",
        "expected_records",
        "input_file",
        "processed_file",
        "summary_file",
        "analysis_file",
        "performance_file",
        "plot_directory",
        "significance_level"
    ]

    missing = [key for key in required if key not in config]

    if missing:
        raise ValueError(f"Missing configuration settings: {missing}")

    if not 0 < float(config["significance_level"]) < 1:
        raise ValueError("Significance level must be between 0 and 1.")

    expected = (
        int(config["total_students"])
        * int(config["attendance_days"])
    )

    if expected != int(config["expected_records"]):
        raise ValueError("Expected record count does not match configuration.")

    return config


def main():

    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s | %(levelname)s | %(message)s"
    )

    start_time = time.perf_counter()

    try:

        config = load_config()

        logging.info("LEVEL 23 STUDENT ATTENDANCE PORTAL")
        logging.info("Generating attendance records...")

        dataframe = generate_attendance(config)

        logging.info("Generated %s records.", len(dataframe))

        if len(dataframe) != int(config["expected_records"]):
            raise ValueError("Unexpected dataset size.")

        logging.info("Validating and processing data...")

        processed = process_attendance(dataframe, config)

        summary = generate_student_summary(
            processed,
            config
        )

        logging.info("Running statistical analysis...")

        results = perform_analysis(
            processed,
            summary,
            config
        )

        elapsed_time = time.perf_counter() - start_time

        performance = {
            "project": "Student Attendance Portal",
            "level": 23,
            "records_processed": int(len(processed)),
            "students_processed": int(summary["student_id"].nunique()),
            "execution_time_seconds": round(elapsed_time, 4),
            "records_per_second": round(
                len(processed) / elapsed_time, 2
            ) if elapsed_time > 0 else None,
            "status": "Success"
        }

        performance_path = Path(config["performance_file"])
        performance_path.parent.mkdir(
            parents=True,
            exist_ok=True
        )

        with performance_path.open(
            "w",
            encoding="utf-8"
        ) as file:
            json.dump(performance, file, indent=4)

        logging.info("Execution completed successfully.")
        logging.info("Records: %s", len(processed))
        logging.info("Execution time: %.4f seconds", elapsed_time)
        logging.info("ANOVA p-value: %.6f",
                     results["anova_analysis"]["p_value"])

        logging.info("Reports saved in reports/")

    except Exception:
        logging.exception("Attendance analysis failed.")
        raise


if __name__ == "__main__":
    main()
