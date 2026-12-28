
REQUIRED_COLUMNS = [
    "job_id",
    "title",
    "company",
    "location",
    "job_type",
    "experience_level",
    "salary",
    "posted_days_ago",
    "applications",
    "remote"
]


def validate_jobs(df):
    if df is None:
        raise ValueError("Dataset cannot be None")

    if df.empty:
        raise ValueError("Dataset cannot be empty")

    missing = set(REQUIRED_COLUMNS) - set(df.columns)

    if missing:
        raise ValueError(
            f"Missing columns: {sorted(missing)}"
        )

    if df["job_id"].isna().any():
        raise ValueError("Job IDs cannot be missing")

    if df["job_id"].duplicated().any():
        raise ValueError("Duplicate job IDs detected")

    if df["salary"].isna().any():
        raise ValueError("Salary cannot contain missing values")

    if not df["salary"].map(
        lambda value: isinstance(value, (int, float))
    ).all():
        raise ValueError("Salary must be numeric")

    if (df["salary"] <= 0).any():
        raise ValueError("Salary must be positive")

    if df["applications"].isna().any():
        raise ValueError("Applications cannot be missing")

    if (df["applications"] < 0).any():
        raise ValueError("Applications cannot be negative")

    if (df["posted_days_ago"] < 0).any():
        raise ValueError("Posting age cannot be negative")

    return True
