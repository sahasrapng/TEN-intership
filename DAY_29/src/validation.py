import pandas as pd


REQUIRED_COLUMNS = [
    "job_id",
    "title",
    "company",
    "location",
    "job_type",
    "experience_level",
    "salary_min",
    "salary_max",
    "posted_days_ago",
    "remote",
    "skills"
]


def validate_jobs(df):
    if not isinstance(df, pd.DataFrame):
        raise TypeError("Input must be a pandas DataFrame.")

    if df.empty:
        raise ValueError("Job dataset cannot be empty.")

    missing = [
        column for column in REQUIRED_COLUMNS
        if column not in df.columns
    ]

    if missing:
        raise ValueError(
            f"Missing required columns: {missing}"
        )

    if df[REQUIRED_COLUMNS].isnull().any().any():
        raise ValueError("Dataset contains missing values.")

    if df["job_id"].duplicated().any():
        raise ValueError("Duplicate job IDs detected.")

    if (df["salary_min"] <= 0).any():
        raise ValueError("Minimum salary must be positive.")

    if (df["salary_max"] < df["salary_min"]).any():
        raise ValueError(
            "Maximum salary cannot be below minimum salary."
        )

    if (df["posted_days_ago"] < 0).any():
        raise ValueError("Invalid job posting date.")

    return True
