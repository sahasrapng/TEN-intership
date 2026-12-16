
"""Student Attendance Portal data processing module."""

import json
import time
from pathlib import Path

import numpy as np
import pandas as pd

from scipy.stats import chi2_contingency
from sklearn.cluster import KMeans
from sklearn.preprocessing import StandardScaler


BASE_DIR = Path(__file__).resolve().parent
CONFIG_PATH = BASE_DIR / "config" / "settings.json"


def load_settings():
    """Load and validate configuration."""

    try:
        with open(CONFIG_PATH, "r", encoding="utf-8") as file:
            settings = json.load(file)

    except FileNotFoundError as exc:
        raise FileNotFoundError("Settings file not found.") from exc

    except json.JSONDecodeError as exc:
        raise ValueError("Invalid JSON configuration.") from exc

    required = [
        "total_students",
        "total_days",
        "target_records",
        "attendance_threshold",
        "number_of_clusters",
        "random_seed",
        "input_file",
        "student_report",
        "cluster_report",
        "low_attendance_report",
        "analysis_report",
        "scraping_enabled",
        "table_urls",
        "allowed_domains",
        "request_timeout",
        "max_response_bytes",
        "max_tables_per_page",
        "scraped_report"
    ]

    for key in required:
        if key not in settings:
            raise ValueError(f"Missing configuration: {key}")

    for key in ["total_students", "total_days", "target_records"]:
        value = settings[key]

        if isinstance(value, bool) or not isinstance(value, int) or value <= 0:
            raise ValueError(f"{key} must be a positive integer.")

    if settings["total_students"] * settings["total_days"] != settings["target_records"]:
        raise ValueError("Student count multiplied by days must equal target records.")

    threshold = settings["attendance_threshold"]

    if isinstance(threshold, bool) or not isinstance(threshold, (int, float)) or not 0 <= threshold <= 100:
        raise ValueError("Attendance threshold must be between 0 and 100.")

    if not isinstance(settings["number_of_clusters"], int) or settings["number_of_clusters"] < 2:
        raise ValueError("At least two clusters are required.")

    if not isinstance(settings["table_urls"], list):
        raise ValueError("table_urls must be a list.")

    if not isinstance(settings["allowed_domains"], list):
        raise ValueError("allowed_domains must be a list.")

    if not isinstance(settings["scraping_enabled"], bool):
        raise ValueError("scraping_enabled must be true or false.")

    if settings["request_timeout"] <= 0:
        raise ValueError("Request timeout must be positive.")

    if settings["max_response_bytes"] <= 0:
        raise ValueError("Maximum response size must be positive.")

    if settings["max_tables_per_page"] <= 0:
        raise ValueError("Maximum tables must be positive.")

    return settings


def generate_attendance_data(settings):
    """Generate 45,000 synthetic attendance records."""

    rng = np.random.default_rng(settings["random_seed"])

    students = settings["total_students"]
    days = settings["total_days"]
    records = settings["target_records"]

    if students * days != records:
        raise ValueError("Incorrect target record count.")

    departments = ["CSE", "ECE", "EEE", "MECH", "CIVIL"]

    student_ids = np.repeat(
        np.arange(1001, 1001 + students),
        days
    )

    student_departments = rng.choice(
        departments,
        size=students
    )

    departments_column = np.repeat(
        student_departments,
        days
    )

    dates = np.tile(
        pd.date_range(
            "2026-01-01",
            periods=days,
            freq="D"
        ),
        students
    )

    probabilities = np.repeat(
        rng.uniform(0.55, 0.98, students),
        days
    )

    random_values = rng.random(records)

    statuses = np.where(
        random_values < probabilities,
        "Present",
        np.where(
            random_values < probabilities + 0.04,
            "Late",
            "Absent"
        )
    )

    leave_mask = rng.random(records) < 0.025
    statuses[leave_mask] = "Leave"

    return pd.DataFrame({
        "student_id": student_ids,
        "department": departments_column,
        "date": dates,
        "status": statuses
    })


def validate_attendance_data(data):
    """Validate attendance records."""

    required = {
        "student_id",
        "department",
        "date",
        "status"
    }

    if not isinstance(data, pd.DataFrame):
        raise TypeError("Input must be a pandas DataFrame.")

    if data.empty:
        raise ValueError("Dataset cannot be empty.")

    missing = required - set(data.columns)

    if missing:
        raise ValueError(f"Missing columns: {sorted(missing)}")

    if data[list(required)].isnull().any().any():
        raise ValueError("Missing values detected.")

    if not pd.api.types.is_numeric_dtype(data["student_id"]):
        raise ValueError("Student IDs must be numeric.")

    ids = data["student_id"].to_numpy(dtype=float)

    if (
        not np.isfinite(ids).all()
        or (ids <= 0).any()
        or (ids % 1 != 0).any()
    ):
        raise ValueError("Student IDs must be positive integers.")

    if data["department"].astype(str).str.strip().eq("").any():
        raise ValueError("Department cannot be empty.")

    valid_statuses = {"Present", "Absent", "Late", "Leave"}

    invalid = set(data["status"].unique()) - valid_statuses

    if invalid:
        raise ValueError(f"Invalid statuses: {invalid}")

    try:
        dates = pd.to_datetime(data["date"], errors="raise")
    except (ValueError, TypeError) as exc:
        raise ValueError("Invalid attendance dates.") from exc

    if data.assign(date=dates).duplicated(
        subset=["student_id", "date"]
    ).any():
        raise ValueError("Duplicate attendance records detected.")

    return True


def calculate_attendance(data, threshold=75):
    """Calculate student-wise attendance."""

    validate_attendance_data(data)

    if isinstance(threshold, bool) or not isinstance(threshold, (int, float)) or not 0 <= threshold <= 100:
        raise ValueError("Threshold must be between 0 and 100.")

    summary = (
        data.groupby("student_id")
        .agg(
            department=("department", "first"),
            total_records=("status", "count"),
            present_days=("status", lambda x: (x == "Present").sum()),
            late_days=("status", lambda x: (x == "Late").sum()),
            absent_days=("status", lambda x: (x == "Absent").sum()),
            leave_days=("status", lambda x: (x == "Leave").sum())
        )
        .reset_index()
    )

    summary["attended_days"] = (
        summary["present_days"] + summary["late_days"]
    )

    summary["eligible_days"] = (
        summary["total_records"] - summary["leave_days"]
    )

    summary["attendance_percentage"] = np.where(
        summary["eligible_days"] > 0,
        summary["attended_days"] / summary["eligible_days"] * 100,
        0
    ).round(2)

    summary["attendance_status"] = np.where(
        summary["attendance_percentage"] < threshold,
        "Low Attendance",
        "Satisfactory"
    )

    return summary


def perform_statistical_analysis(data, summary, threshold=75):
    """Perform department-wise chi-square analysis."""

    validate_attendance_data(data)

    department_data = summary.copy()

    department_data["low_attendance"] = (
        department_data["attendance_percentage"] < threshold
    )

    table = pd.crosstab(
        department_data["department"],
        department_data["low_attendance"]
    )

    if table.shape[0] < 2 or table.shape[1] < 2:
        return {
            "chi_square_statistic": None,
            "p_value": None,
            "degrees_of_freedom": None,
            "interpretation": "Insufficient category variation."
        }

    statistic, p_value, degrees, expected = chi2_contingency(table)

    return {
        "chi_square_statistic": round(float(statistic), 4),
        "p_value": round(float(p_value), 6),
        "degrees_of_freedom": int(degrees),
        "interpretation": (
            "Significant association detected."
            if p_value < 0.05
            else "No significant association detected."
        )
    }


def cluster_students(summary, number_of_clusters=3, random_seed=42):
    """Apply K-Means clustering to attendance behaviour."""

    if not isinstance(summary, pd.DataFrame) or summary.empty:
        raise ValueError("A non-empty student summary is required.")

    features = [
        "attendance_percentage",
        "absent_days",
        "late_days",
        "leave_days"
    ]

    if not set(features).issubset(summary.columns):
        raise ValueError("Required clustering features are missing.")

    values = summary[features].to_numpy(dtype=float)

    if not np.isfinite(values).all():
        raise ValueError("Invalid clustering values.")

    if isinstance(number_of_clusters, bool) or not isinstance(number_of_clusters, int) or number_of_clusters < 2:
        raise ValueError("At least two clusters are required.")

    count = min(number_of_clusters, len(summary))

    if count < 2:
        raise ValueError("At least two students are required.")

    scaler = StandardScaler()
    scaled = scaler.fit_transform(values)

    model = KMeans(
        n_clusters=count,
        random_state=random_seed,
        n_init=10
    )

    result = summary.copy()
    result["cluster"] = model.fit_predict(scaled)

    return result


def process_attendance(data, settings):
    """Execute attendance analysis and clustering."""

    start = time.perf_counter()

    validate_attendance_data(data)

    summary = calculate_attendance(
        data,
        settings["attendance_threshold"]
    )

    clustered = cluster_students(
        summary,
        settings["number_of_clusters"],
        settings["random_seed"]
    )

    elapsed = time.perf_counter() - start

    statistics = perform_statistical_analysis(
        data,
        summary,
        settings["attendance_threshold"]
    )

    total = len(data)
    low_count = int(
        (
            summary["attendance_percentage"]
            < settings["attendance_threshold"]
        ).sum()
    )

    report = {
        "project": "Student Attendance Portal",
        "total_records": total,
        "total_students": int(summary["student_id"].nunique()),
        "average_attendance": round(
            float(summary["attendance_percentage"].mean()), 2
        ),
        "low_attendance_students": low_count,
        "satisfactory_students": len(summary) - low_count,
        "attendance_threshold": settings["attendance_threshold"],
        "processing_time_seconds": round(elapsed, 4),
        "records_per_second": round(total / elapsed, 2) if elapsed else 0,
        "statistical_analysis": statistics
    }

    return clustered, report
