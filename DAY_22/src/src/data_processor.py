
"""Clean and analyze dirty student attendance data."""

import json
import time
from pathlib import Path

import numpy as np
import pandas as pd


REQUIRED_COLUMNS = [
    "student_id",
    "date",
    "subject",
    "attendance_percentage"
]


def validate_input(df):
    """Validate the input dataset."""

    if not isinstance(df, pd.DataFrame):
        raise TypeError("Input must be a pandas DataFrame.")

    if df.empty:
        raise ValueError("Input dataset is empty.")

    missing_columns = set(REQUIRED_COLUMNS) - set(df.columns)

    if missing_columns:
        raise ValueError(
            f"Missing required columns: {sorted(missing_columns)}"
        )

    if df["student_id"].isna().any():
        raise ValueError("Student IDs cannot be missing.")

    if df["subject"].isna().any():
        raise ValueError("Subject names cannot be missing.")

    return True


def calculate_statistics(series):
    """Calculate descriptive statistics and sample standard deviation."""

    numeric = pd.to_numeric(series, errors="coerce")
    numeric = numeric.where(numeric.between(0, 100))

    return {
        "count": int(numeric.count()),
        "mean": round(float(numeric.mean()), 2),
        "variance": round(float(numeric.var()), 2),
        "standard_deviation": round(float(numeric.std()), 2),
        "missing_values": int(numeric.isna().sum())
    }


def clean_attendance(df, config):
    """Clean records using grouped forward fill and backward fill."""

    validate_input(df)

    start_time = time.perf_counter()

    original_count = len(df)

    data = df.copy()

    # Convert dates and attendance values into usable formats.
    data["date"] = pd.to_datetime(
        data["date"],
        errors="coerce"
    )

    data["attendance_percentage"] = pd.to_numeric(
        data["attendance_percentage"],
        errors="coerce"
    )

    # Remove rows with unusable dates.
    data = data.dropna(subset=["date"])

    # Remove duplicate student-subject-date records.
    data = data.drop_duplicates(
        subset=["student_id", "subject", "date"],
        keep="first"
    )

    # Convert impossible percentages into missing values.
    minimum = config["attendance_min"]
    maximum = config["attendance_max"]

    data.loc[
        ~data["attendance_percentage"].between(
            minimum,
            maximum
        ),
        "attendance_percentage"
    ] = np.nan

    # Measure statistics before filling missing values.
    before_stats = calculate_statistics(
        data["attendance_percentage"]
    )

    # Sort records before applying time-ordered filling.
    group_columns = config["group_columns"]

    data = data.sort_values(
        group_columns + ["date"]
    ).reset_index(drop=True)

    numeric_columns = config["numeric_columns"]

    # Apply forward fill followed by backward fill
    # within each student's subject group.
    if config["fill_strategy"] == "ffill_bfill":

        for column in numeric_columns:
            data[column] = (
                data.groupby(
                    group_columns,
                    sort=False
                )[column]
                .transform(lambda series: series.ffill().bfill())
            )

    else:
        raise ValueError("Unsupported fill strategy.")

    # Fill groups that contain no valid attendance values.
    for column in numeric_columns:
        data[column] = data[column].fillna(
            data[column].median()
        )

    # Final fallback for an entirely missing numeric column.
    for column in numeric_columns:
        data[column] = data[column].fillna(0)

    # Ensure the final attendance range is valid.
    data["attendance_percentage"] = data[
        "attendance_percentage"
    ].clip(minimum, maximum)

    after_stats = calculate_statistics(
        data["attendance_percentage"]
    )

    processing_time = time.perf_counter() - start_time

    report = {
        "original_records": int(original_count),
        "cleaned_records": int(len(data)),
        "removed_records": int(original_count - len(data)),
        "records_processed": int(original_count),
        "missing_values_before": before_stats["missing_values"],
        "missing_values_after": after_stats["missing_values"],
        "standard_deviation_before": before_stats[
            "standard_deviation"
        ],
        "standard_deviation_after": after_stats[
            "standard_deviation"
        ],
        "statistics_before": before_stats,
        "statistics_after": after_stats,
        "fill_strategy": config["fill_strategy"],
        "processing_time_seconds": round(processing_time, 4),
        "records_per_second": round(
            original_count / processing_time,
            2
        ) if processing_time > 0 else 0
    }

    return data, report


def save_outputs(cleaned_data, report, config):
    """Save cleaned records and performance information."""

    output_path = Path(config["output_file"])
    report_path = Path(config["performance_file"])

    output_path.parent.mkdir(
        parents=True,
        exist_ok=True
    )

    report_path.parent.mkdir(
        parents=True,
        exist_ok=True
    )

    cleaned_data.to_csv(output_path, index=False)

    with open(report_path, "w", encoding="utf-8") as file:
        json.dump(report, file, indent=4)

    return output_path, report_path
