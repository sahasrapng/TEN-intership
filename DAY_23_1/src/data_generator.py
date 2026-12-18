
"""Generate synthetic attendance records."""

from pathlib import Path

import numpy as np
import pandas as pd


def generate_attendance(config):

    students = int(config["total_students"])
    days = int(config["attendance_days"])

    if students <= 0 or days <= 0:
        raise ValueError("Students and days must be positive.")

    if not config["departments"]:
        raise ValueError("At least one department is required.")

    rng = np.random.default_rng(config["random_seed"])

    student_ids = np.arange(1001, 1001 + students)

    departments = rng.choice(
        config["departments"],
        size=students
    )

    dates = pd.date_range(
        config["start_date"],
        periods=days,
        freq="D"
    )

    department_effects = {
        "CSE": 0.04,
        "ECE": 0.02,
        "EEE": 0.00,
        "MECH": -0.02,
        "CIVIL": -0.04
    }

    # Each student has a persistent attendance tendency.
    student_propensity = rng.beta(
        9,
        2,
        size=students
    )

    records = []

    for index, student_id in enumerate(student_ids):

        department = departments[index]

        base_probability = np.clip(
            student_propensity[index]
            + department_effects.get(department, 0),
            0.55,
            0.97
        )

        for day_index, date in enumerate(dates):

            weekday_effect = (
                -0.025 if date.weekday() == 0
                else 0.015 if date.weekday() == 4
                else 0
            )

            time_effect = 0.015 * np.sin(
                2 * np.pi * day_index / 30
            )

            attendance_probability = np.clip(
                base_probability
                + weekday_effect
                + time_effect
                + rng.normal(0, 0.025),
                0.40,
                0.99
            )

            leave_probability = 0.04
            late_probability = 0.06

            probabilities = [
                (1 - leave_probability)
                * attendance_probability
                * (1 - late_probability),

                (1 - leave_probability)
                * (1 - attendance_probability),

                (1 - leave_probability)
                * attendance_probability
                * late_probability,

                leave_probability
            ]

            status = rng.choice(
                ["Present", "Absent", "Late", "Leave"],
                p=probabilities
            )

            records.append({
                "student_id": int(student_id),
                "department": str(department),
                "date": date.strftime("%Y-%m-%d"),
                "status": status
            })

    dataframe = pd.DataFrame(records)

    expected = students * days

    if len(dataframe) != expected:
        raise RuntimeError("Incorrect number of generated records.")

    output = Path(config["input_file"])
    output.parent.mkdir(parents=True, exist_ok=True)

    dataframe.to_csv(output, index=False)

    return dataframe
