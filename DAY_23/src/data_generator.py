
"""Generate synthetic student attendance data."""

from pathlib import Path

import numpy as np
import pandas as pd


def generate_attendance(config):
    """Generate attendance records using external configuration."""

    total_students = int(config["total_students"])
    attendance_days = int(config["attendance_days"])
    seed = int(config["random_seed"])

    if total_students <= 0 or attendance_days <= 0:
        raise ValueError("Student count and attendance days must be positive.")

    departments = config["departments"]
    statuses = config["statuses"]
    probabilities = config["status_probabilities"]

    if len(statuses) != len(probabilities):
        raise ValueError("Statuses and probabilities must have equal lengths.")

    if not np.isclose(sum(probabilities), 1.0):
        raise ValueError("Status probabilities must sum to 1.")

    if any(p < 0 for p in probabilities):
        raise ValueError("Probabilities cannot be negative.")

    rng = np.random.default_rng(seed)

    student_ids = np.arange(1001, 1001 + total_students)

    student_departments = rng.choice(
        departments,
        size=total_students
    )

    dates = pd.date_range(
        start="2026-01-01",
        periods=attendance_days,
        freq="D"
    )

    records = []

    for index, student_id in enumerate(student_ids):

        department = student_departments[index]

        # Department-based attendance variation.
        department_adjustment = {
            "CSE": 0.03,
            "ECE": 0.01,
            "EEE": 0.00,
            "MECH": -0.02,
            "CIVIL": -0.04
        }.get(department, 0.0)

        probabilities_for_student = np.array(probabilities, dtype=float)

        # Adjust probabilities while preserving a valid distribution.
        adjustment = np.clip(
            department_adjustment,
            -0.08,
            0.08
        )

        probabilities_for_student[0] += adjustment
        probabilities_for_student[1] -= adjustment

        probabilities_for_student = np.maximum(
            probabilities_for_student,
            0
        )

        probabilities_for_student /= probabilities_for_student.sum()

        student_statuses = rng.choice(
            statuses,
            size=attendance_days,
            p=probabilities_for_student
        )

        for date, status in zip(dates, student_statuses):
            records.append({
                "student_id": int(student_id),
                "department": department,
                "date": date.strftime("%Y-%m-%d"),
                "status": status
            })

    dataframe = pd.DataFrame(records)

    expected = total_students * attendance_days

    if len(dataframe) != expected:
        raise RuntimeError("Generated record count is incorrect.")

    output_path = Path(config["input_file"])
    output_path.parent.mkdir(parents=True, exist_ok=True)

    dataframe.to_csv(output_path, index=False)

    return dataframe
