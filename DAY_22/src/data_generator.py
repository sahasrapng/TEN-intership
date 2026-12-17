
"""Generate synthetic dirty student attendance data."""

import numpy as np
import pandas as pd


def generate_dirty_data(config):
    """Generate attendance records with missing, invalid and duplicate values."""

    total_records = int(config["total_records"])
    total_students = int(config["total_students"])
    seed = int(config["random_seed"])

    if total_records <= 0 or total_students <= 0:
        raise ValueError("Record and student counts must be positive.")

    rng = np.random.default_rng(seed)

    records_per_student = int(np.ceil(total_records / total_students))

    records = []

    subjects = [
        "Mathematics",
        "Python",
        "Statistics",
        "Database",
        "Machine Learning"
    ]

    dates = pd.date_range(
        start="2026-01-01",
        periods=records_per_student,
        freq="D"
    )

    for student_number in range(total_students):
        subject = subjects[student_number % len(subjects)]

        for day_number in range(records_per_student):
            if len(records) >= total_records:
                break

            attendance = rng.normal(82, 12)
            attendance = float(np.clip(attendance, 0, 100))

            records.append({
                "student_id": f"STU{student_number + 1:04d}",
                "date": dates[day_number],
                "subject": subject,
                "attendance_percentage": round(attendance, 2)
            })

    df = pd.DataFrame(records)

    # Introduce duplicate records.
    duplicate_count = int(total_records * config["duplicate_ratio"])

    for index in range(duplicate_count):
        if index + 1 < len(df):
            df.loc[index + 1] = df.loc[index].values

    # Introduce missing values.
    missing_count = int(total_records * config["missing_ratio"])

    if missing_count:
        missing_indices = rng.choice(
            total_records,
            size=missing_count,
            replace=False
        )
        df.loc[missing_indices, "attendance_percentage"] = np.nan

    # Introduce invalid attendance percentages.
    invalid_count = int(total_records * config["invalid_ratio"])

    if invalid_count:
        invalid_indices = rng.choice(
            total_records,
            size=invalid_count,
            replace=False
        )

        invalid_values = rng.choice(
            [-25, -10, 110, 125, 150],
            size=invalid_count
        )

        df.loc[
            invalid_indices,
            "attendance_percentage"
        ] = invalid_values

    # Convert a portion of values to strings to simulate dirty input.
    df["attendance_percentage"] = df[
        "attendance_percentage"
    ].astype(object)

    return df
