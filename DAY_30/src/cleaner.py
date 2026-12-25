import pandas as pd


NUMERIC_COLUMNS = [
    "salary_min",
    "salary_max",
    "experience_years",
    "posted_days_ago"
]


def inspect_dataset(df):
    if not isinstance(df, pd.DataFrame):
        raise TypeError("Expected a pandas DataFrame.")

    return {
        "total_records": len(df),
        "duplicate_records": int(
            df["job_id"].duplicated().sum()
        ),
        "missing_values": {
            key: int(value)
            for key, value in df.isnull().sum().items()
        },
        "standard_deviation": {
            key: (
                float(value)
                if pd.notna(value) else None
            )
            for key, value in (
                df[NUMERIC_COLUMNS].std().items()
            )
        }
    }


def clean_dataset(df, fill_columns):
    if not isinstance(df, pd.DataFrame):
        raise TypeError("Expected a pandas DataFrame.")

    if "job_id" not in df.columns:
        raise ValueError("Missing required job_id column.")

    if not df.columns.is_unique:
        raise ValueError("Duplicate column names detected.")

    df = df.copy()

    # Remove duplicate job records.
    df = df.drop_duplicates(
        subset=["job_id"],
        keep="first"
    )

    # Standardize text fields.
    for column in ["title", "company", "location",
                   "employment_type"]:
        df[column] = (
            df[column]
            .astype("string")
            .str.strip()
            .str.title()
        )

    # Convert invalid numeric entries to missing values.
    for column in NUMERIC_COLUMNS:
        df[column] = pd.to_numeric(
            df[column],
            errors="coerce"
        )

    # Validate numerical ranges.
    df.loc[
        df["salary_min"] < 0, "salary_min"
    ] = float("nan")

    df.loc[
        df["salary_max"] < 0, "salary_max"
    ] = float("nan")

    df.loc[
        df["experience_years"].lt(0)
        | df["experience_years"].gt(40),
        "experience_years"
    ] = float("nan")

    # Remove impossible salary ranges.
    invalid_salary = (
        df["salary_min"].notna()
        & df["salary_max"].notna()
        & (df["salary_max"] < df["salary_min"])
    )

    df.loc[
        invalid_salary,
        ["salary_min", "salary_max"]
    ] = float("nan")

    # Forward fill followed by backward fill.
    for column in fill_columns:
        if column not in df.columns:
            raise ValueError(
                f"Invalid fill column: {column}"
            )

        df[column] = (
            df[column]
            .ffill()
            .bfill()
        )

    return df.reset_index(drop=True)
