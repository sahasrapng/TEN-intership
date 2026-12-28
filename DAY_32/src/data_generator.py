import numpy as np
import pandas as pd


def generate_customers(record_count, random_seed=42):
    if isinstance(record_count, bool) or not isinstance(record_count, int):
        raise ValueError("record_count must be an integer")

    if record_count <= 0:
        raise ValueError("record_count must be positive")

    rng = np.random.default_rng(random_seed)

    # Hidden synthetic behavior groups used only to create realistic patterns.
    # They are not included as model features.
    segment = rng.choice(4, size=record_count, p=[0.30, 0.25, 0.25, 0.20])

    profiles = [
        # applications, views, experience, salary, inactivity, saved jobs
        (8, 25, 1, 35000, 18, 3),
        (35, 90, 4, 65000, 7, 12),
        (65, 160, 8, 105000, 3, 22),
        (18, 45, 12, 135000, 14, 8),
    ]

    applications = np.zeros(record_count)
    profile_views = np.zeros(record_count)
    experience = np.zeros(record_count)
    expected_salary = np.zeros(record_count)
    inactive_days = np.zeros(record_count)
    saved_jobs = np.zeros(record_count)

    for group, values in enumerate(profiles):
        mask = segment == group
        size = int(mask.sum())

        applications[mask] = rng.poisson(values[0], size)
        profile_views[mask] = rng.poisson(values[1], size)
        experience[mask] = np.clip(
            rng.normal(values[2], 1.5, size), 0, 35
        )
        expected_salary[mask] = np.clip(
            rng.normal(values[3], 12000, size), 15000, 400000
        )
        inactive_days[mask] = np.clip(
            rng.normal(values[4], 5, size), 0, 90
        )
        saved_jobs[mask] = rng.poisson(values[5], size)

    skills_count = rng.integers(1, 31, record_count)
    response_rate = np.clip(
        rng.beta(2, 5, record_count), 0, 1
    )

    return pd.DataFrame({
        "customer_id": np.arange(1, record_count + 1),
        "applications": applications.astype(int),
        "profile_views": profile_views.astype(int),
        "experience_years": experience.round(1),
        "expected_salary": expected_salary.round(2),
        "inactive_days": inactive_days.round(1),
        "saved_jobs": saved_jobs.astype(int),
        "skills_count": skills_count,
        "response_rate": response_rate.round(4),
    })
