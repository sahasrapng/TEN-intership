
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
    """Load and validate application settings."""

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

        if not all(
            isinstance(settings[key], int)
            and not isinstance(settings[key], bool)
            and settings[key] > 0
            for key in [
                "total_students",
                "total_days",
                "target_records"
            ]
        ):
            raise ValueError("Record configuration values must be positive integers.")

        threshold = settings["attendance_threshold"]

        if (
            isinstance(threshold, bool)
            or not isinstance(threshold, (int, float))
            or not 0 <= threshold <= 100
        ):
            raise ValueError("Attendance threshold must be between 0 and 100.")

        if (
            isinstance(settings["number_of_clusters"], bool)
            or not isinstance(settings["number_of_clusters"], int)
            or settings["number_of_clusters"] < 2
        ):
            raise ValueError("At least two clusters are required.")

        if (
            isinstance(settings["random_seed"], bool)
            or not isinstance(settings["random_seed"], int)
        ):
            raise ValueError("Random seed must be an integer.")

        for key in [
            "input_file",
            "student_report",
            "cluster_report",
            "low_attendance_report",
            "report_file"
        ]:
            if not isinstance(settings[key], str) or not settings[key].strip():
                raise ValueError(f"Invalid file path configuration: {key}")

        return settings

    except FileNotFoundError as exc:
        raise FileNotFoundError(
            "Settings file was not found."
        ) from exc

    except json.JSONDecodeError as exc:
        raise ValueError("Invalid JSON configuration.") from exc


def generate_attendance_data(settings):
    """Generate synthetic student attendance records."""

    total_students = settings["total_students"]
    total_days = settings["total_days"]
    target_records = settings["target_records"]

    if total_students * total_days != target_records:
        raise ValueError(
            "total_students multiplied by total_days "
            "must equal target_records."
        )

    rng = np.random.default_rng(settings["random_seed"])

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

    student_attendance_rates = rng.uniform(
        0.55,
        0.98,
        size=total_students
    )

    attendance_probabilities = np.repeat(
        student_attendance_rates,
        total_days
    )

    random_values = rng.random(target_records)

    statuses = np.where(
        random_values < attendance_probabilities,
        "Present",
        np.where(
            random_values < attendance_probabilities + 0.04,
            "Late",
            "Absent"
        )
    )

    leave_mask = rng.random(target_records) < 0.025
    statuses[leave_mask] = "Leave"

    data = pd.DataFrame({
        "student_id": student_ids,
        "department": department_values,
        "date": dates,
        "status": statuses
    })

    return data


def validate_attendance_data(data):
    """Validate attendance dataset structure and values."""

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

    if (
        not np.isfinite(data["student_id"].to_numpy(dtype=float)).all()
        or (data["student_id"] <= 0).any()
        or (data["student_id"] % 1 != 0).any()
    ):
        raise ValueError("Student IDs must be positive integers.")

    if (
        data["department"].astype(str).str.strip().eq("").any()
    ):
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
        dates = pd.to_datetime(data["date"], errors="raise")

        if dates.isna().any():
            raise ValueError("Attendance dates cannot be missing.")

    except (ValueError, TypeError) as exc:
        raise ValueError("Invalid attendance dates.") from exc

    if data.assign(
        date=dates
    ).duplicated(
        subset=["student_id", "date"]
    ).any():
        raise ValueError("Duplicate student attendance records found.")

    return True


def calculate_attendance(data, threshold=75):
    """Calculate student-wise attendance statistics."""

    validate_attendance_data(data)

    if (
        isinstance(threshold, bool)
        or not isinstance(threshold, (int, float))
        or not 0 <= threshold <= 100
    ):
        raise ValueError("Threshold must be between 0 and 100.")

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


def perform_statistical_analysis(data, summary, threshold=75):
    """Perform chi-square statistical analysis using SciPy."""

    validate_attendance_data(data)

    if (
        isinstance(threshold, bool)
        or not isinstance(threshold, (int, float))
        or not 0 <= threshold <= 100
    ):
        raise ValueError("Threshold must be between 0 and 100.")

    department_data = summary.copy()

    department_data["low_attendance"] = (
        department_data["attendance_percentage"] < threshold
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
            "degrees_of_freedom": None,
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

    if not isinstance(summary, pd.DataFrame):
        raise TypeError("Summary must be a pandas DataFrame.")

    if summary.empty:
        raise ValueError("Cannot cluster an empty student summary.")

    if (
        isinstance(number_of_clusters, bool)
        or not isinstance(number_of_clusters, int)
        or number_of_clusters < 2
    ):
        raise ValueError("At least two clusters are required.")

    if (
        isinstance(random_seed, bool)
        or not isinstance(random_seed, int)
    ):
        raise ValueError("Random seed must be an integer.")

    required_features = [
        "attendance_percentage",
        "absent_days",
        "late_days",
        "leave_days"
    ]

    missing_features = set(required_features) - set(summary.columns)

    if missing_features:
        raise ValueError(
            f"Missing clustering features: {sorted(missing_features)}"
        )

    features = summary[required_features].copy()

    if not np.isfinite(features.to_numpy(dtype=float)).all():
        raise ValueError("Clustering features contain invalid values.")

    cluster_count = min(
        number_of_clusters,
        len(features)
    )

    if cluster_count < 2:
        raise ValueError(
            "At least two students are required for clustering."
        )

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


def generate_analysis_report(
    data,
    summary,
    settings,
    elapsed_time
):
    """Generate overall attendance analysis."""

    total_records = len(data)
    total_students = summary["student_id"].nunique()

    average_attendance = float(
        summary["attendance_percentage"].mean()
    )

    threshold = settings["attendance_threshold"]

    low_attendance_count = int(
        (
            summary["attendance_percentage"] < threshold
        ).sum()
    )

    statistics = perform_statistical_analysis(
        data,
        summary,
        threshold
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
        "attendance_threshold": threshold,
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
