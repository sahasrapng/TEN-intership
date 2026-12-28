def validate_jobs(df):
    required_columns = {
        "job_id",
        "job_title",
        "job_type",
        "location",
        "experience_years",
        "applications",
        "posted_days_ago",
        "posting_date",
        "remote",
        "company_size_employees",
        "salary",
    }

    missing = required_columns - set(df.columns)

    if missing:
        raise ValueError(f"Missing columns: {sorted(missing)}")

    if df.empty:
        raise ValueError("Dataset cannot be empty")

    if df["job_id"].isna().any():
        raise ValueError("Job IDs cannot be missing")

    if df["job_id"].duplicated().any():
        raise ValueError("Duplicate job IDs found")

    numeric_columns = [
        "experience_years",
        "applications",
        "posted_days_ago",
        "remote",
        "company_size_employees",
        "salary",
    ]

    for column in numeric_columns:
        if df[column].isna().any():
            raise ValueError(f"{column} contains missing values")

        if not df[column].map(
            lambda value: isinstance(value, (int, float))
        ).all():
            raise ValueError(f"{column} must contain numeric values")

    if (df["experience_years"] < 0).any():
        raise ValueError("Experience cannot be negative")

    if (df["applications"] < 0).any():
        raise ValueError("Applications cannot be negative")

    if (df["posted_days_ago"] < 0).any():
        raise ValueError("Posting age cannot be negative")

    if (df["company_size_employees"] <= 0).any():
        raise ValueError("Company size must be positive")

    if (df["salary"] <= 0).any():
        raise ValueError("Salary must be positive")

    if not df["remote"].isin([0, 1]).all():
        raise ValueError("Remote must contain only 0 or 1")

    if df["posting_date"].isna().any():
        raise ValueError("Posting dates cannot be missing")

    return True
