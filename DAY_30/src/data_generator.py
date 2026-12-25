import numpy as np
import pandas as pd


def generate_dirty_jobs(
    record_count=90000,
    seed=42,
    missing_ratio=0.08,
    duplicate_ratio=0.02
):
    if record_count <= 0:
        raise ValueError("Record count must be positive.")

    if not 0 <= missing_ratio <= 1:
        raise ValueError("Invalid missing ratio.")

    if not 0 <= duplicate_ratio <= 1:
        raise ValueError("Invalid duplicate ratio.")

    rng = np.random.default_rng(seed)

    companies = [
        "Google", "Microsoft", "Amazon",
        "Infosys", "TCS", "Wipro",
        "Accenture", "Deloitte"
    ]

    titles = [
        "Data Analyst", "Data Scientist",
        "Python Developer", "ML Engineer",
        "Business Analyst", "Software Engineer"
    ]

    locations = [
        "Hyderabad", "Bangalore",
        "Chennai", "Mumbai", "Pune",
        "Visakhapatnam", "Delhi"
    ]

    employment_types = [
        "Full-Time", "Part-Time",
        "Contract", "Internship"
    ]

    df = pd.DataFrame({
        "job_id": np.arange(1, record_count + 1),
        "title": rng.choice(titles, record_count),
        "company": rng.choice(companies, record_count),
        "location": rng.choice(locations, record_count),
        "employment_type": rng.choice(
            employment_types, record_count
        ),
        "salary_min": rng.integers(
            20000, 150000, record_count
        ).astype(float),
        "salary_max": rng.integers(
            50000, 250000, record_count
        ).astype(float),
        "experience_years": rng.integers(
            0, 15, record_count
        ).astype(float),
        "posted_days_ago": rng.integers(
            0, 90, record_count
        ),
        "remote": rng.choice(
            [True, False], record_count
        )
    })

    # Introduce missing values.
    columns = [
        "location", "employment_type",
        "salary_min", "salary_max",
        "experience_years", "remote"
    ]

    for column in columns:
        mask = rng.random(record_count) < missing_ratio
        df.loc[mask, column] = np.nan

    # Introduce duplicate job IDs.
    duplicate_count = int(record_count * duplicate_ratio)

    if duplicate_count:
        duplicate_indices = rng.choice(
            record_count,
            size=duplicate_count,
            replace=False
        )

        source_indices = rng.choice(
            record_count,
            size=duplicate_count,
            replace=True
        )

        df.iloc[duplicate_indices] = (
            df.iloc[source_indices].to_numpy()
        )

    # Introduce inconsistent text formatting.
    df["location"] = df["location"].replace({
        "Hyderabad": " hyderabad ",
        "Bangalore": "BANGALORE",
        "Chennai": " chennai"
    })

    # Introduce invalid numerical values.
    invalid_count = min(100, record_count)

    df.loc[
        df.index[:invalid_count],
        "experience_years"
    ] = -5

    df.loc[
        df.index[invalid_count:invalid_count * 2],
        "salary_min"
    ] = -1000

    return df
