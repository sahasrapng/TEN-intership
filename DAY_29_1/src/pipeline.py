import json
import time
from pathlib import Path

import numpy as np
import pandas as pd
from scipy import stats
from sklearn.preprocessing import LabelEncoder

from src.scraper import scrape_multiple_urls
from src.cleaner import clean_jobs


def run_pipeline(config_path="config.json"):
    start = time.perf_counter()

    config_path = Path(config_path)

    if not config_path.exists():
        raise FileNotFoundError("Configuration file not found.")

    with open(config_path, encoding="utf-8") as file:
        config = json.load(file)

    urls = config.get("target_urls", [])

    if not isinstance(urls, list) or not urls:
        raise ValueError(
            "Add at least one permitted public portal URL "
            "to config.json."
        )

    records = scrape_multiple_urls(
        urls=urls,
        record_limit=config["record_limit"],
        timeout=config["request_timeout"],
        delay=config["request_delay"],
        user_agent=config["user_agent"]
    )

    jobs = clean_jobs(records)

    # Identify potential salary columns
    salary_columns = [
        column for column in jobs.columns
        if "salary" in column or "pay" in column
    ]

    # Encode categorical columns for analysis
    encoded_columns = []

    for column in jobs.select_dtypes(
        include=["object", "string"]
    ).columns:
        if column in ("source_url",):
            continue

        if jobs[column].nunique() > 1:
            encoder = LabelEncoder()

            jobs[f"{column}_encoded"] = encoder.fit_transform(
                jobs[column].fillna("Unknown").astype(str)
            )

            encoded_columns.append(column)

    # Statistical analysis of numeric columns
    numeric_columns = jobs.select_dtypes(
        include=np.number
    ).columns.tolist()

    statistical_report = {}

    for column in numeric_columns:
        values = jobs[column].dropna()

        if len(values) > 1:
            statistical_report[column] = {
                "mean": float(values.mean()),
                "std": float(values.std()),
                "median": float(values.median()),
                "zscore_outliers": int(
                    (np.abs(stats.zscore(values, nan_policy="omit")) > 3).sum()
                ) if values.std() > 0 else 0
            }

    output_path = Path(config["output_file"])
    output_path.parent.mkdir(parents=True, exist_ok=True)

    jobs.to_csv(output_path, index=False)

    elapsed = time.perf_counter() - start

    report = {
        "records_processed": int(len(jobs)),
        "record_limit": config["record_limit"],
        "processing_time_seconds": round(elapsed, 4),
        "records_per_second": round(
            len(jobs) / max(elapsed, 0.000001), 2
        ),
        "memory_usage_mb": round(
            jobs.memory_usage(deep=True).sum() / (1024 ** 2),
            2
        ),
        "salary_columns_detected": salary_columns,
        "encoded_columns": encoded_columns,
        "statistical_analysis": statistical_report,
        "status": "Success"
    }

    report_path = Path(config["performance_file"])
    report_path.parent.mkdir(parents=True, exist_ok=True)

    with open(report_path, "w", encoding="utf-8") as file:
        json.dump(report, file, indent=4)

    return jobs, report
