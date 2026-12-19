
"""Generate synthetic student attendance records."""

import json
from pathlib import Path

import numpy as np
import pandas as pd


def load_settings(settings_path="config/settings.json"):
    """Load and validate project settings."""
    path = Path(settings_path)

    if not path.exists():
        raise FileNotFoundError(f"Settings file not found: {path}")

    with path.open("r", encoding="utf-8") as file:
        settings = json.load(file)

    required = [
        "record_count",
        "student_count",
        "days",
        "start_date",
        "random_seed",
        "output_file",
        "performance_file",
        "attendance_statuses",
        "status_probabilities",
        "departments"
    ]

    missing = [key for key in required if key not in settings]
    if missing:
        raise ValueError(f"Missing settings: {missing}")

    if settings["record_count"] <= 0:
        raise ValueError("record_count must be positive")

    if settings["student_count"] <= 0 or settings["days"] <= 0:
        raise ValueError("student_count and days must be positive")

    if settings["student_count"] * settings["days"] != settings["record_count"]:
        raise ValueError(
            "record_count must equal student_count multiplied by days"
        )

    probabilities = settings["status_probabilities"]

    if len(probabilities) != len(settings["attendance_statuses"]):
        raise ValueError("Status and probability counts do not match")

    if not np.isclose(sum(probabilities), 1.0):
        raise ValueError("Status probabilities must sum to 1")

    if any(value < 0 for value in probabilities):
        raise ValueError("Probabilities cannot be negative")

    if not settings["departments"]:
        raise ValueError("At least one department is required")

    return settings


def generate_attendance_data(settings):
    """Generate reproducible synthetic attendance data."""
    rng = np.random.default_rng(settings["random_seed"])

    student_count = settings["student_count"]
    days = settings["days"]
    record_count = settings["record_count"]

    student_ids = np.repeat(
        [f"STU{i:04d}" for i in range(1, student_count + 1)],
        days
    )

    dates = np.tile(
        pd.date_range(
            start=settings["start_date"],
            periods=days,
            freq="D"
        ),
        student_count
    )

    student_departments = rng.choice(
        settings["departments"],
        size=student_count
    )

    departments = np.repeat(student_departments, days)

    student_years = rng.choice(
        [1, 2, 3, 4],
        size=student_count,
        p=[0.28, 0.27, 0.25, 0.20]
    )

    years = np.repeat(student_years, days)

    statuses = rng.choice(
        settings["attendance_statuses"],
        size=record_count,
        p=settings["status_probabilities"]
    )

    data = pd.DataFrame({
        "student_id": student_ids,
        "date": dates,
        "department": departments,
        "year": years,
        "status": statuses
    })

    return data


def validate_attendance_data(data):
    """Validate the generated or uploaded attendance dataset."""
    required_columns = {
        "student_id",
        "date",
        "department",
        "year",
        "status"
    }

    if not isinstance(data, pd.DataFrame):
        raise TypeError("Input must be a pandas DataFrame")

    missing = required_columns.difference(data.columns)

    if missing:
        raise ValueError(f"Missing required columns: {sorted(missing)}")

    if data.empty:
        raise ValueError("Attendance dataset is empty")

    if data[list(required_columns)].isnull().any().any():
        raise ValueError("Required columns contain missing values")

    allowed_statuses = {"Present", "Absent", "Late", "Leave"}

    if not set(data["status"].unique()).issubset(allowed_statuses):
        raise ValueError("Dataset contains an unsupported attendance status")

    if not pd.api.types.is_datetime64_any_dtype(data["date"]):
        raise ValueError("The date column must contain datetime values")

    if data["student_id"].astype(str).str.strip().eq("").any():
        raise ValueError("Student IDs cannot be empty")

    return True


def generate_and_save(settings):
    """Generate, validate and save the dataset."""
    data = generate_attendance_data(settings)
    validate_attendance_data(data)

    output_path = Path(settings["output_file"])
    output_path.parent.mkdir(parents=True, exist_ok=True)

    data.to_csv(output_path, index=False)

    return data
