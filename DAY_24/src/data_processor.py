"""Validate attendance data and engineer student features."""

import pandas as pd
import numpy as np


REQUIRED_COLUMNS = {
    "student_id",
    "department",
    "date",
    "status"
}

VALID_STATUSES = {
    "Present",
    "Late",
    "Absent",
    "Leave"
}


def validate_attendance_data(
    data,
    expected_records=None
):

    if not isinstance(data, pd.DataFrame):
        raise TypeError(
            "Input must be a pandas DataFrame."
        )

    missing = REQUIRED_COLUMNS - set(data.columns)

    if missing:
        raise ValueError(
            f"Missing required columns: {sorted(missing)}"
        )

    if data.empty:
        raise ValueError(
            "Attendance data is empty."
        )

    if data[list(REQUIRED_COLUMNS)].isnull().any().any():
        raise ValueError(
            "Required columns contain null values."
        )

    if expected_records is not None:
        if len(data) != expected_records:
            raise ValueError(
                f"Expected {expected_records:,} records; "
                f"found {len(data):,}."
            )

    if not data["status"].isin(VALID_STATUSES).all():

        invalid = sorted(
            set(data["status"]) - VALID_STATUSES
        )

        raise ValueError(
            f"Unsupported attendance statuses: {invalid}"
        )

    if data["student_id"].astype(str).str.strip().eq("").any():
        raise ValueError(
            "Student ID cannot be blank."
        )

    parsed_dates = pd.to_datetime(
        data["date"],
        errors="coerce"
    )

    if parsed_dates.isna().any():
        raise ValueError(
            "Date contains invalid values."
        )

    if data.duplicated(
        ["student_id", "date"]
    ).any():

        raise ValueError(
            "Duplicate student/date records found."
        )


def longest_absence_run(group):

    flags = group["status"].eq("Absent").tolist()

    best = 0
    current = 0

    for flag in flags:

        if flag:
            current += 1
        else:
            current = 0

        best = max(best, current)

    return best


def build_student_features(data):

    validate_attendance_data(data)

    work = data.copy()

    work["date"] = pd.to_datetime(
        work["date"],
        errors="raise"
    )

    work = work.sort_values(
        ["student_id", "date"]
    )

    work["attended"] = (
        work["status"]
        .isin(["Present", "Late"])
        .astype(int)
    )

    work["is_late"] = (
        work["status"].eq("Late").astype(int)
    )

    work["is_absent"] = (
        work["status"].eq("Absent").astype(int)
    )

    work["is_leave"] = (
        work["status"].eq("Leave").astype(int)
    )

    grouped = work.groupby(
        "student_id",
        sort=True
    )

    features = grouped.agg(
        department=("department", "first"),
        total_days=("status", "size"),
        attended_days=("attended", "sum"),
        late_days=("is_late", "sum"),
        absent_days=("is_absent", "sum"),
        leave_days=("is_leave", "sum"),
        first_date=("date", "min"),
        last_date=("date", "max")
    )

    eligible_days = (
        features["total_days"] - features["leave_days"]
    ).clip(lower=1)

    features["attendance_rate"] = (
        features["attended_days"] / eligible_days
    )

    features["absence_rate"] = (
        features["absent_days"] / eligible_days
    )

    features["late_rate"] = (
        features["late_days"] / eligible_days
    )

    features["leave_rate"] = (
        features["leave_days"]
        / features["total_days"].clip(lower=1)
    )

    # Recent 20 attendance records.

    recent = (
        work.groupby("student_id", sort=True)
        .tail(20)
    )

    recent_stats = recent.groupby("student_id").agg(
        recent_attendance_rate=("attended", "mean"),
        recent_absence_rate=("is_absent", "mean")
    )

    features = features.join(recent_stats)

    # Attendance consistency.

    consistency = (
        work.groupby("student_id")["attended"]
        .std()
        .fillna(0)
    )

    features["attendance_consistency"] = (
        1 - consistency.clip(0, 0.5) / 0.5
    )

    # Longest consecutive absence streak.

    streaks = {
        student_id: longest_absence_run(group)
        for student_id, group in work.groupby(
            "student_id",
            sort=True
        )
    }

    features["longest_absence_streak"] = (
        pd.Series(streaks)
        .reindex(features.index)
        .astype(int)
    )

    numeric_columns = [
        "attendance_rate",
        "absence_rate",
        "late_rate",
        "leave_rate",
        "recent_attendance_rate",
        "recent_absence_rate",
        "attendance_consistency",
        "longest_absence_streak"
    ]

    features[numeric_columns] = (
        features[numeric_columns].fillna(0)
    )

    values = features[numeric_columns].to_numpy(
        dtype=float
    )

    if not np.isfinite(values).all():
        raise ValueError(
            "Feature engineering produced non-finite values."
        )

    return features.reset_index()
