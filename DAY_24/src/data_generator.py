"""Generate synthetic student attendance records."""

import numpy as np
import pandas as pd


def generate_attendance_data(
    students=600,
    days=100,
    random_state=42
):
    """Generate deterministic attendance data."""

    if students < 2 or days < 2:
        raise ValueError(
            "Students and days must both be at least 2."
        )

    rng = np.random.default_rng(random_state)

    profiles = rng.choice(
        [
            "consistent",
            "irregular",
            "at_risk",
            "late_prone"
        ],
        size=students,
        p=[0.35, 0.25, 0.20, 0.20]
    )

    probabilities = {
        "consistent": [0.91, 0.04, 0.03, 0.02],
        "irregular": [0.68, 0.08, 0.19, 0.05],
        "at_risk": [0.43, 0.04, 0.48, 0.05],
        "late_prone": [0.62, 0.25, 0.10, 0.03]
    }

    statuses_list = [
        "Present",
        "Late",
        "Absent",
        "Leave"
    ]

    rows = []

    start_date = pd.Timestamp("2026-01-05")

    for student_idx, profile in enumerate(
        profiles,
        start=1
    ):

        statuses = rng.choice(
            statuses_list,
            size=days,
            p=probabilities[profile]
        )

        department = (
            f"DEPT-{(student_idx - 1) % 5 + 1}"
        )

        for day_idx, status in enumerate(statuses):

            attendance_date = (
                start_date
                + pd.Timedelta(days=day_idx)
            )

            rows.append({
                "student_id": f"STU{student_idx:05d}",
                "department": department,
                "date": attendance_date.date().isoformat(),
                "status": status
            })

    return pd.DataFrame(rows)
