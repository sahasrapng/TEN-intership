
"""Data preparation and metrics for the attendance dashboard."""

import pandas as pd

from src.data_generator import validate_attendance_data


def prepare_attendance_data(data):
    """Validate and prepare attendance records."""
    validate_attendance_data(data)

    prepared = data.copy()
    prepared["date"] = pd.to_datetime(
        prepared["date"],
        errors="raise"
    )

    prepared["month"] = prepared["date"].dt.to_period("M").astype(str)
    prepared["day_name"] = prepared["date"].dt.day_name()

    prepared["attended"] = prepared["status"].isin(
        ["Present", "Late"]
    ).astype(int)

    prepared["absent"] = (
        prepared["status"] == "Absent"
    ).astype(int)

    return prepared


def calculate_kpis(data):
    """Calculate overall attendance metrics."""
    if data.empty:
        return {
            "total_records": 0,
            "total_students": 0,
            "attendance_rate": 0.0,
            "absence_rate": 0.0
        }

    eligible = data[data["status"] != "Leave"]

    attendance_rate = (
        eligible["attended"].mean() * 100
        if not eligible.empty else 0.0
    )

    absence_rate = (
        eligible["absent"].mean() * 100
        if not eligible.empty else 0.0
    )

    return {
        "total_records": int(len(data)),
        "total_students": int(data["student_id"].nunique()),
        "attendance_rate": round(float(attendance_rate), 2),
        "absence_rate": round(float(absence_rate), 2)
    }


def daily_attendance(data):
    """Return daily attendance percentages."""
    eligible = data[data["status"] != "Leave"]

    if eligible.empty:
        return pd.DataFrame(columns=["date", "attendance_rate"])

    result = (
        eligible.groupby("date", as_index=False)
        .agg(
            attendance_rate=("attended", "mean"),
            records=("student_id", "count")
        )
    )

    result["attendance_rate"] *= 100
    return result


def monthly_attendance(data):
    """Return monthly attendance percentages."""
    eligible = data[data["status"] != "Leave"]

    if eligible.empty:
        return pd.DataFrame(columns=["month", "attendance_rate"])

    result = (
        eligible.groupby("month", as_index=False)
        .agg(
            attendance_rate=("attended", "mean"),
            records=("student_id", "count")
        )
    )

    result["attendance_rate"] *= 100
    return result


def student_summary(data):
    """Calculate attendance performance for each student."""
    eligible = data[data["status"] != "Leave"]

    if eligible.empty:
        return pd.DataFrame(
            columns=["student_id", "attendance_rate", "total_classes"]
        )

    result = (
        eligible.groupby("student_id", as_index=False)
        .agg(
            attendance_rate=("attended", "mean"),
            total_classes=("status", "count"),
            absences=("absent", "sum")
        )
    )

    result["attendance_rate"] *= 100

    return result.sort_values("attendance_rate")
