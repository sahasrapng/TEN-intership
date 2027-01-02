import pandas as pd

REQUIRED_COLUMNS = [
    "movie_id",
    "title",
    "genre",
    "release_year",
    "rating",
    "runtime",
    "popularity",
    "vote_count",
    "language"
]

NUMERIC_COLUMNS = [
    "release_year",
    "rating",
    "runtime",
    "popularity",
    "vote_count"
]

FILL_COLUMNS = [
    "genre",
    "release_year",
    "rating",
    "runtime",
    "popularity",
    "language"
]


def validate_data(df):
    if not isinstance(df, pd.DataFrame):
        raise TypeError("Input must be a pandas DataFrame")

    if df.empty:
        raise ValueError("Input dataset is empty")

    missing_columns = [
        column for column in REQUIRED_COLUMNS
        if column not in df.columns
    ]

    if missing_columns:
        raise ValueError(
            f"Missing required columns: {missing_columns}"
        )

    if df["movie_id"].isna().any():
        raise ValueError("movie_id cannot contain missing values")

    return True


def inspect_dirty_data(df):
    validate_data(df)

    numeric_data = df[NUMERIC_COLUMNS].apply(
        pd.to_numeric,
        errors="coerce"
    )

    standard_deviation = numeric_data.std().to_dict()

    return {
        "record_count": int(len(df)),
        "missing_values": {
            key: int(value)
            for key, value in df.isna().sum().to_dict().items()
        },
        "duplicate_rows": int(df.duplicated().sum()),
        "standard_deviation": {
            key: (
                None if pd.isna(value) else round(float(value), 4)
            )
            for key, value in standard_deviation.items()
        }
    }


def clean_movie_data(df, fill_strategy="both"):
    validate_data(df)

    if fill_strategy not in {"forward", "backward", "both"}:
        raise ValueError(
            "fill_strategy must be forward, backward, or both"
        )

    cleaned = df.copy()

    # Remove exact duplicate rows.
    cleaned = cleaned.drop_duplicates().reset_index(drop=True)

    # Standardize text columns.
    for column in ["title", "genre", "language"]:
        cleaned[column] = cleaned[column].apply(
            lambda value: value.strip().title()
            if isinstance(value, str)
            else value
        )

    # Convert numeric columns safely.
    for column in NUMERIC_COLUMNS:
        cleaned[column] = pd.to_numeric(
            cleaned[column],
            errors="coerce"
        )

    # Replace invalid values with missing values.
    cleaned.loc[
        ~cleaned["release_year"].between(1888, 2027),
        "release_year"
    ] = float("nan")

    cleaned.loc[
        ~cleaned["rating"].between(0, 10),
        "rating"
    ] = float("nan")

    cleaned.loc[
        ~cleaned["runtime"].between(1, 600),
        "runtime"
    ] = float("nan")

    cleaned.loc[
        ~cleaned["popularity"].between(0, 100),
        "popularity"
    ] = float("nan")

    cleaned.loc[
        cleaned["vote_count"] < 0,
        "vote_count"
    ] = float("nan")

    cleaned = cleaned.sort_values(
        ["release_year", "movie_id"],
        na_position="last"
    ).reset_index(drop=True)

    # Apply the selected missing-value strategy.
    if fill_strategy == "forward":
        cleaned[FILL_COLUMNS] = cleaned[FILL_COLUMNS].ffill()

    elif fill_strategy == "backward":
        cleaned[FILL_COLUMNS] = cleaned[FILL_COLUMNS].bfill()

    else:
        cleaned[FILL_COLUMNS] = (
            cleaned[FILL_COLUMNS].ffill().bfill()
        )

    # Apply fallback values if missing values remain.
    fallback_values = {
        "genre": "Unknown",
        "release_year": 2000,
        "rating": 0,
        "runtime": 0,
        "popularity": 0,
        "language": "Unknown"
    }

    for column, fallback in fallback_values.items():
        cleaned[column] = cleaned[column].fillna(fallback)

    cleaned["release_year"] = cleaned["release_year"].round().astype(int)
    cleaned["runtime"] = cleaned["runtime"].round().astype(int)
    cleaned["vote_count"] = cleaned["vote_count"].fillna(0).astype(int)

    cleaned["rating"] = cleaned["rating"].round(2)
    cleaned["popularity"] = cleaned["popularity"].round(2)

    return cleaned.reset_index(drop=True)
