
import numpy as np
import pandas as pd


JOB_TITLES = [
    "Data Analyst",
    "Data Scientist",
    "Python Developer",
    "Software Engineer",
    "Business Analyst",
    "ML Engineer",
    "Web Developer",
    "Cloud Engineer"
]

JOB_TYPES = ["Full-time", "Part-time", "Contract", "Internship"]

EXPERIENCE_LEVELS = ["Entry", "Mid", "Senior"]

LOCATIONS = [
    "Hyderabad",
    "Bangalore",
    "Chennai",
    "Mumbai",
    "Delhi",
    "Pune",
    "Visakhapatnam"
]


def generate_jobs(record_count, random_seed=42):
    if not isinstance(record_count, int) or isinstance(record_count, bool):
        raise ValueError("record_count must be an integer")

    if record_count <= 0:
        raise ValueError("record_count must be positive")

    rng = np.random.default_rng(random_seed)

    experience = rng.choice(
        EXPERIENCE_LEVELS,
        size=record_count,
        p=[0.35, 0.40, 0.25]
    )

    base_salary = np.select(
        [
            experience == "Entry",
            experience == "Mid",
            experience == "Senior"
        ],
        [40000, 85000, 150000]
    )

    salary = base_salary + rng.gamma(
        shape=2.0,
        scale=12000,
        size=record_count
    )

if salary_min <= 0 or salary_max <= salary_min:
    raise ValueError("Invalid salary limits")

salary = np.clip(salary, salary_min, salary_max)
    jobs = pd.DataFrame({
        "job_id": np.arange(1, record_count + 1),
        "title": rng.choice(JOB_TITLES, record_count),
        "company": [
            f"Company_{i}" for i in
            rng.integers(1, 1501, record_count)
        ],
        "location": rng.choice(LOCATIONS, record_count),
        "job_type": rng.choice(JOB_TYPES, record_count),
        "experience_level": experience,
        "salary": salary.round(2),
        "posted_days_ago": rng.integers(
            0, 181, record_count
        ),
        "applications": rng.poisson(
            lam=35, size=record_count
        ),
        "remote": rng.choice(
            [True, False], record_count
        )
    })

    return jobs
