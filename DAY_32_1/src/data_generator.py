
import numpy as np
import pandas as pd


JOB_CATEGORIES = [
    "Data Science",
    "Software Development",
    "Data Analytics",
    "Cloud Computing",
    "Cybersecurity"
]

LOCATIONS = [
    "Hyderabad",
    "Bangalore",
    "Chennai",
    "Mumbai",
    "Vizag"
]

RECRUITMENT_CHANNELS = [
    "Website",
    "Mobile App",
    "Referral",
    "Job Portal"
]


def generate_sales(record_count, random_seed=42):
    if isinstance(record_count, bool) or not isinstance(record_count, int):
        raise ValueError("Record count must be an integer")

    if record_count <= 0:
        raise ValueError("Record count must be positive")

    rng = np.random.default_rng(random_seed)

    categories = rng.choice(JOB_CATEGORIES, record_count)
    locations = rng.choice(LOCATIONS, record_count)
    channels = rng.choice(RECRUITMENT_CHANNELS, record_count)

    applications = rng.integers(10, 500, record_count)
    successful_hires = np.minimum(
        rng.poisson(12, record_count),
        applications
    )

    average_fee = rng.uniform(500, 5000, record_count)
    revenue = np.round(successful_hires * average_fee, 2)

    dates = (
        pd.Timestamp("2025-01-01")
        + pd.to_timedelta(
            rng.integers(0, 365, record_count),
            unit="D"
        )
    )

    return pd.DataFrame({
        "sale_id": np.arange(1, record_count + 1),
        "job_category": categories,
        "location": locations,
        "recruitment_channel": channels,
        "applications": applications,
        "successful_hires": successful_hires,
        "average_fee": np.round(average_fee, 2),
        "revenue": revenue,
        "sale_date": dates
    })
