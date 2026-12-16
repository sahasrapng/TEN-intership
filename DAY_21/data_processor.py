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
    """Load application settings from JSON."""

    try:
        with open(CONFIG_PATH, "r", encoding="utf-8") as file:
            settings = json.load(file)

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
            "report_file"
        ]

        for key in required:
            if key not in settings:
                raise ValueError(f"Missing configuration: {key}")

        if settings["total_students"] <= 0:
            raise ValueError("total_students must be positive")

        if settings["total_days"] <= 0:
            raise ValueError("total_days must be positive")

        if settings["target_records"] <= 0:
            raise ValueError("target_records must be positive")

        if not 0 <= settings["attendance_threshold"] <= 100:
            raise ValueError("Attendance threshold must be between 0 and 100")

        if settings["number_of_clusters"] < 2:
            raise ValueError("At least two clusters are required")

        return settings

    except FileNotFoundError as exc:
        raise FileNotFoundError("Settings file was not found.") from exc


def generate_attendance_data(settings):
    """Generate synthetic student attendance records."""

    rng = np.random.default_rng(settings["random_seed"])

    total_students = settings["total_students"]
    total_days = settings["total_days"]

    if total_students * total_days != settings["target_records"]:
        raise ValueError(
            "total_students multiplied by total_days "
            "must equal target_records."
        )

    departments = ["CSE", "ECE", "EEE", "MECH", "CIVIL"]

    student_ids = np.repeat(
        np.arange(1001, 1001 + total_students),
        total_days
    )

    student_departments = rng.choice(
        departments,
        size=total_students
    )

    department_values = np.repeat(
        student_departments,
        total_days
    )

    dates = np.tile(
        pd.date_range(
            start="2026-01-01",
            periods=total_days,
            freq="D"
        ),
        total_students
    )

    # Each student receives a different attendance probability.
    student_attendance_rates = rng.uniform(
        0.55,
        0.98,
        size=total_students
    )

    attendance_probabilities = np.repeat(
        student_attendance_rates,
        total_days
    )

    random_values = rng.random(settings["target_records"])

    statuses = np.where(
        random_values < attendance_probabilities,
        "Present",
        np.where(
            random_values < attendance_probabilities + 0.04,
            "Late",
            "Absent"
        )
    )

    # Introduce a small number of approved leaves.
    leave_mask = rng.random(settings["target_records"]) < 0.025
    statuses[leave_mask] = "Leave"

    data = pd.DataFrame({
        "student_id": student_ids,
        "department": department_values,
        "date": dates,
        "status": statuses
    })

    return data


def validate_attendance_data(data):
    """Validate the attendance dataset."""

    required_columns = {
        "student_id",
        "department",
        "date",
        "status"
    }

    if not isinstance(data, pd.DataFrame):
        raise TypeError("Input must be a pandas DataFrame.")

    if data.empty:
        raise ValueError("Attendance dataset cannot be empty.")

    missing_columns = required_columns - set(data.columns)

    if missing_columns:
        raise ValueError(
            f"Missing columns: {sorted(missing_columns)}"
        )

    if data[list(required_columns)].isnull().any().any():
        raise ValueError("Dataset contains missing required values.")

    if not pd.api.types.is_numeric_dtype(data["student_id"]):
        raise ValueError("Student IDs must be numeric.")

    if (data["student_id"] <= 0).any():
        raise ValueError("Student IDs must be positive.")

    if data["department"].astype(str).str.strip().eq("").any():
        raise ValueError("Department cannot be empty.")

    valid_statuses = {
        "Present",
        "Absent",
        "Late",
        "Leave"
    }

    invalid_statuses = set(data["status"].unique()) - valid_statuses

    if invalid_statuses:
        raise ValueError(
            f"Invalid attendance statuses: {invalid_statuses}"
        )

    try:
        pd.to_datetime(data["date"], errors="raise")
    except (ValueError, TypeError) as exc:
        raise ValueError("Invalid attendance dates.") from exc

    if data.duplicated(
        subset=["student_id", "date"]
    ).any():
        raise ValueError("Duplicate student attendance records found.")

    return True


def calculate_attendance(data, threshold=75):
    """Calculate student-wise attendance statistics."""

    validate_attendance_data(data)

    working_data = data.copy()

    working_data["date"] = pd.to_datetime(
        working_data["date"]
    )

    summary = (
        working_data
        .groupby("student_id")
        .agg(
            department=("department", "first"),
            total_records=("status", "count"),
            present_days=(
                "status",
                lambda x: (x == "Present").sum()
            ),
            late_days=(
                "status",
                lambda x: (x == "Late").sum()
            ),
            absent_days=(
                "status",
                lambda x: (x == "Absent").sum()
            ),
            leave_days=(
                "status",
                lambda x: (x == "Leave").sum()
            )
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
        (
            summary["attended_days"]
            / summary["eligible_days"]
        ) * 100,
        0
    )

    summary["attendance_percentage"] = (
        summary["attendance_percentage"].round(2)
    )

    summary["attendance_status"] = np.where(
        summary["attendance_percentage"] < threshold,
        "Low Attendance",
        "Satisfactory"
    )

    return summary


def perform_statistical_analysis(data, summary):
    """Perform attendance analysis using SciPy."""

    validate_attendance_data(data)

    department_data = summary.copy()

    department_data["low_attendance"] = (
        department_data["attendance_percentage"]
        < 75
    )

    contingency_table = pd.crosstab(
        department_data["department"],
        department_data["low_attendance"]
    )

    if (
        contingency_table.shape[0] < 2
        or contingency_table.shape[1] < 2
    ):
        return {
            "chi_square_statistic": None,
            "p_value": None,
            "interpretation": (
                "Insufficient category variation for chi-square analysis."
            )
        }

    statistic, p_value, degrees, expected = chi2_contingency(
        contingency_table
    )

    interpretation = (
        "A statistically significant association exists between "
        "department and low attendance."
        if p_value < 0.05
        else
        "No statistically significant association was detected "
        "between department and low attendance."
    )

    return {
        "chi_square_statistic": round(float(statistic), 4),
        "p_value": round(float(p_value), 6),
        "degrees_of_freedom": int(degrees),
        "interpretation": interpretation
    }


def cluster_students(summary, number_of_clusters=3, random_seed=42):
    """Group students based on attendance behaviour."""

    if summary.empty:
        raise ValueError("Cannot cluster an empty student summary.")

    features = summary[
        [
            "attendance_percentage",
            "absent_days",
            "late_days",
            "leave_days"
        ]
    ].copy()

    if not np.isfinite(features.to_numpy()).all():
        raise ValueError("Clustering features contain invalid values.")

    cluster_count = min(
        number_of_clusters,
        len(features)
    )

    if cluster_count < 2:
        raise ValueError("At least two students are required for clustering.")

    scaler = StandardScaler()
    scaled_features = scaler.fit_transform(features)

    model = KMeans(
        n_clusters=cluster_count,
        random_state=random_seed,
        n_init=10
    )

    result = summary.copy()

    result["cluster"] = model.fit_predict(
        scaled_features
    )

    return result


def generate_analysis_report(data, summary, settings, elapsed_time):
    """Create overall attendance analysis."""

    total_records = len(data)
    total_students = summary["student_id"].nunique()

    average_attendance = float(
        summary["attendance_percentage"].mean()
    )

    low_attendance_count = int(
        (
            summary["attendance_percentage"]
            < settings["attendance_threshold"]
        ).sum()
    )

    statistics = perform_statistical_analysis(
        data,
        summary
    )

    return {
        "project": "Student Attendance Portal",
        "total_records": total_records,
        "total_students": total_students,
        "average_attendance": round(average_attendance, 2),
        "low_attendance_students": low_attendance_count,
        "satisfactory_students": (
            total_students - low_attendance_count
        ),
        "attendance_threshold": settings["attendance_threshold"],
        "processing_time_seconds": round(elapsed_time, 4),
        "records_per_second": round(
            total_records / elapsed_time,
            2
        ) if elapsed_time > 0 else 0,
        "statistical_analysis": statistics
    }


def process_attendance(data, settings):
    """Run the complete attendance processing pipeline."""

    start_time = time.perf_counter()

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

    elapsed_time = time.perf_counter() - start_time

    report = generate_analysis_report(
        data,
        summary,
        settings,
        elapsed_time
    )

    return clustered, report
