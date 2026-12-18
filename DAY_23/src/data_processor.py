
"""Validate and process attendance records."""

from pathlib import Path

import pandas as pd


REQUIRED_COLUMNS = [
    "student_id",
    "department",
    "date",
    "status"
]

VALID_STATUSES = {
    "Present",
    "Absent",
    "Late",
    "Leave"
}


def validate_data(dataframe):

    if not isinstance(dataframe, pd.DataFrame):
        raise TypeError("Input must be a pandas DataFrame.")

    missing_columns = set(REQUIRED_COLUMNS) - set(dataframe.columns)

    if missing_columns:
        raise ValueError(
            f"Missing required columns: {sorted(missing_columns)}"
        )

    if dataframe.empty:
        raise ValueError("Attendance dataset cannot be empty.")

    dataframe = dataframe[REQUIRED_COLUMNS].copy()

    if dataframe.isnull().any().any():
        raise ValueError("Dataset contains missing values.")

    dataframe["student_id"] = pd.to_numeric(
        dataframe["student_id"],
        errors="raise"
    )

    if (dataframe["student_id"] <= 0).any():
        raise ValueError("Student IDs must be positive.")

    if not (dataframe["student_id"] % 1 == 0).all():
        raise ValueError("Student IDs must be integers.")

    dataframe["student_id"] = dataframe["student_id"].astype(int)

    dataframe["date"] = pd.to_datetime(
        dataframe["date"],
        errors="raise"
    )

    invalid_statuses = set(dataframe["status"]) - VALID_STATUSES

    if invalid_statuses:
        raise ValueError(
            f"Invalid attendance statuses: {invalid_statuses}"
        )

    if dataframe.duplicated(
        subset=["student_id", "date"]
    ).any():
        raise ValueError("Duplicate student-date records found.")

    return dataframe


def process_attendance(dataframe, config):

    dataframe = validate_data(dataframe)

    dataframe["attended"] = dataframe["status"].isin(
        ["Present", "Late"]
    ).astype(int)

    dataframe["counted_day"] = (
        dataframe["status"] != "Leave"
    ).astype(int)

    output_path = Path(config["processed_file"])
    output_path.parent.mkdir(parents=True, exist_ok=True)

    dataframe.to_csv(output_path, index=False)

    return dataframe


def generate_student_summary(dataframe, config):

    summary = dataframe.groupby(
        ["student_id", "department"],
        as_index=False
    ).agg(
        total_days=("counted_day", "sum"),
        attended_days=("attended", "sum"),
        absent_days=("status", lambda x: (x == "Absent").sum()),
        late_days=("status", lambda x: (x == "Late").sum()),
        leave_days=("status", lambda x: (x == "Leave").sum())
    )

    summary["attendance_percentage"] = (
        summary["attended_days"]
        / summary["total_days"].replace(0, float("nan"))
        * 100
    ).round(2)

    summary["attendance_percentage"] = (
        summary["attendance_percentage"].fillna(0)
    )

    summary["attendance_category"] = summary[
        "attendance_percentage"
    ].apply(
        lambda value: (
            "Low"
            if value < config["low_attendance_threshold"]
            else "Satisfactory"
        )
    )

    output_path = Path(config["summary_file"])
    output_path.parent.mkdir(parents=True, exist_ok=True)

    summary.to_csv(output_path, index=False)

    return summary
