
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

JOB_TYPES = [
    "Full-time",
    "Part-time",
    "Contract",
    "Internship"
]

EXPERIENCE_LEVELS = [
    "Entry",
    "Mid",
    "Senior"
]

LOCATIONS = [
    "Hyderabad",
    "Bangalore",
    "Chennai",
    "Mumbai",
    "Delhi",
    "Pune",
    "Visakhapatnam"
]


def generate_jobs(
    record_count,
    random_seed=42,
    salary_min=25000,
    salary_max=250000
):
    """Generate reproducible synthetic job board records."""

    if (
        not isinstance(record_count, int)
        or isinstance(record_count, bool)
        or record_count <= 0
    ):
        raise ValueError(
            "record_count must be a positive integer"
        )

    if (
        not isinstance(random_seed, int)
        or isinstance(random_seed, bool)
    ):
        raise ValueError("random_seed must be an integer")

    if (
        not isinstance(salary_min, (int, float))
        or not isinstance(salary_max, (int, float))
        or isinstance(salary_min, bool)
        or isinstance(salary_max, bool)
    ):
        raise ValueError("Salary limits must be numeric")

    if salary_min <= 0 or salary_max <= salary_min:
        raise ValueError("Invalid salary limits")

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

    salary = np.clip(
        salary,
        salary_min,
        salary_max
    )

    jobs = pd.DataFrame({
        "job_id": np.arange(1, record_count + 1),

        "title": rng.choice(
            JOB_TITLES,
            size=record_count
        ),

        "company": [
            f"Company_{i}"
            for i in rng.integers(
                1, 1501, size=record_count
            )
        ],

        "location": rng.choice(
            LOCATIONS,
            size=record_count
        ),

        "job_type": rng.choice(
            JOB_TYPES,
            size=record_count
        ),

        "experience_level": experience,

        "salary": salary.round(2),

        "posted_days_ago": rng.integers(
            0, 181, size=record_count
        ),

        "applications": rng.poisson(
            lam=35,
            size=record_count
        ),

        "remote": rng.choice(
            [True, False],
            size=record_count
        )
    })

    return jobs
