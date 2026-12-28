def validate_customers(df):
    required = {
        "customer_id",
        "applications",
        "profile_views",
        "experience_years",
        "expected_salary",
        "inactive_days",
        "saved_jobs",
        "skills_count",
        "response_rate",
    }

    missing = required - set(df.columns)

    if missing:
        raise ValueError(f"Missing columns: {sorted(missing)}")

    if df.empty:
        raise ValueError("Customer dataset cannot be empty")

    if df["customer_id"].isna().any():
        raise ValueError("Customer IDs cannot be missing")

    if df["customer_id"].duplicated().any():
        raise ValueError("Duplicate customer IDs found")

    numeric_columns = required - {"customer_id"}

    for column in numeric_columns:
        if df[column].isna().any():
            raise ValueError(f"{column} contains missing values")

        if not df[column].map(
            lambda value: isinstance(value, (int, float))
        ).all():
            raise ValueError(f"{column} must contain numeric values")

    nonnegative_columns = [
        "applications",
        "profile_views",
        "experience_years",
        "expected_salary",
        "inactive_days",
        "saved_jobs",
        "skills_count",
    ]

    for column in nonnegative_columns:
        if (df[column] < 0).any():
            raise ValueError(f"{column} cannot contain negative values")

    if (df["expected_salary"] <= 0).any():
        raise ValueError("Expected salary must be positive")

    if not df["response_rate"].between(0, 1).all():
        raise ValueError("Response rate must be between 0 and 1")

    return True
