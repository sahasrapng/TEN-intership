import json
import time
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.stats import zscore
from sklearn.preprocessing import LabelEncoder

from src.data_generator import generate_jobs
from src.validation import validate_jobs


def run_pipeline(config_path="config.json"):
    start_time = time.perf_counter()

    config_path = Path(config_path)

    if not config_path.exists():
        raise FileNotFoundError(
            f"Configuration not found: {config_path}"
        )

    with open(config_path, "r", encoding="utf-8") as file:
        config = json.load(file)

    count = config["record_count"]

    if not isinstance(count, int) or count < 1:
        raise ValueError("Invalid record count.")

    jobs = generate_jobs(
        record_count=count,
        random_seed=config["random_seed"]
    )

    validate_jobs(jobs)

    # Salary feature engineering
    jobs["average_salary"] = (
        jobs["salary_min"] + jobs["salary_max"]
    ) / 2

    jobs["salary_range"] = (
        jobs["salary_max"] - jobs["salary_min"]
    )

    # NumPy calculations
    jobs["salary_category"] = np.select(
        [
            jobs["average_salary"] < 100000,
            jobs["average_salary"] < 250000
        ],
        [
            "Low",
            "Medium"
        ],
        default="High"
    )

    # SciPy statistical analysis
    if jobs["average_salary"].std() > 0:
        scores = zscore(
            jobs["average_salary"],
            nan_policy="omit"
        )
        jobs["salary_zscore"] = scores
    else:
        jobs["salary_zscore"] = 0.0

    jobs["salary_outlier"] = (
        jobs["salary_zscore"].abs() > 3
    )

    # Scikit-learn categorical encoding
    encoder = LabelEncoder()

    jobs["job_type_encoded"] = encoder.fit_transform(
        jobs["job_type"]
    )

    # Save processed dataset
    output_path = Path(config["output_file"])
    output_path.parent.mkdir(
        parents=True, exist_ok=True
    )

    jobs.to_csv(output_path, index=False)

    # Performance measurement
    elapsed_time = time.perf_counter() - start_time

    report = {
        "total_records": len(jobs),
        "processing_time_seconds": round(elapsed_time, 4),
        "records_per_second": round(
            len(jobs) / max(elapsed_time, 0.000001), 2
        ),
        "memory_usage_mb": round(
            jobs.memory_usage(deep=True).sum() / (1024 ** 2),
            2
        ),
        "duplicate_records": int(
            jobs["job_id"].duplicated().sum()
        ),
        "salary_outliers": int(
            jobs["salary_outlier"].sum()
        ),
        "status": "Success"
    }

    report_path = Path(config["performance_file"])
    report_path.parent.mkdir(
        parents=True, exist_ok=True
    )

    with open(report_path, "w", encoding="utf-8") as file:
        json.dump(report, file, indent=4)

    return jobs, report
