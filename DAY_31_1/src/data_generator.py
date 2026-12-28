import numpy as np
import pandas as pd


JOB_TYPES = ["Data Science", "Software", "Analytics", "Management", "Design"]
LOCATIONS = ["Hyderabad", "Bangalore", "Chennai", "Mumbai", "Pune"]
TITLES = [
    "Data Analyst",
    "Data Scientist",
    "Python Developer",
    "Software Engineer",
    "Business Analyst",
]


def generate_jobs(record_count, random_seed=42):
    if isinstance(record_count, bool) or not isinstance(record_count, int):
        raise ValueError("record_count must be an integer")

    if record_count <= 0:
        raise ValueError("record_count must be positive")

    rng = np.random.default_rng(random_seed)

    experience = rng.integers(0, 21, record_count)
    applications = rng.poisson(35, record_count)
    posted_days = rng.integers(0, 91, record_count)
    remote = rng.integers(0, 2, record_count)
    company_size = rng.integers(20, 10001, record_count)

    job_type = rng.choice(JOB_TYPES, record_count)
    location = rng.choice(LOCATIONS, record_count)
    title = rng.choice(TITLES, record_count)

    # Synthetic posting dates based on a fixed reference date.
    reference_date = pd.Timestamp("2026-12-28")
    posting_dates = (
        reference_date - pd.to_timedelta(posted_days, unit="D")
    )

    # Synthetic salary formula. These are simulated relationships,
    # not claims about actual job-market salaries.
    role_premium = pd.Series(job_type).map({
        "Data Science": 18000,
        "Software": 14000,
        "Analytics": 9000,
        "Management": 22000,
        "Design": 7000,
    }).to_numpy()

    demand_ratio = applications / (posted_days + 1)
    month_effect = np.sin(2 * np.pi * posting_dates.month.to_numpy() / 12)

    noise = rng.normal(0, 8500, record_count)

    salary = (
        32000
        + role_premium
        + experience * 2800
        + (experience ** 2) * 180
        + remote * 4000
        + np.log1p(company_size) * 1000
        + demand_ratio * 1200
        + month_effect * 1500
        + experience * remote * 500
        + noise
    )

    salary = np.clip(salary, 20000, 350000).round(2)

    return pd.DataFrame({
        "job_id": np.arange(1, record_count + 1),
        "job_title": title,
        "job_type": job_type,
        "location": location,
        "experience_years": experience,
        "applications": applications,
        "posted_days_ago": posted_days,
        "posting_date": posting_dates,
        "remote": remote,
        "company_size_employees": company_size,
        "salary": salary,
    })
