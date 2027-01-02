import numpy as np
import pandas as pd


def generate_dirty_movies(
    record_count=130000,
    random_seed=42,
    missing_rate=0.08,
    duplicate_rate=0.02
):
    if record_count <= 0:
        raise ValueError("record_count must be positive")

    if not 0 <= missing_rate < 1:
        raise ValueError("missing_rate must be between 0 and 1")

    if not 0 <= duplicate_rate < 1:
        raise ValueError("duplicate_rate must be between 0 and 1")

    rng = np.random.default_rng(random_seed)

    genres = ["Action", "Comedy", "Drama", "Thriller", "Romance"]
    languages = ["English", "Hindi", "Telugu", "Tamil", "Korean"]

    df = pd.DataFrame({
        "movie_id": np.arange(1, record_count + 1),
        "title": [f"Movie {i}" for i in range(1, record_count + 1)],
        "genre": rng.choice(genres, record_count),
        "release_year": rng.integers(1980, 2027, record_count),
        "rating": rng.uniform(1, 10, record_count).round(2),
        "runtime": rng.integers(60, 240, record_count),
        "popularity": rng.uniform(0, 100, record_count).round(2),
        "vote_count": rng.integers(0, 100000, record_count),
        "language": rng.choice(languages, record_count)
    })

    # Introduce missing values into selected columns.
    columns_with_missing = [
        "genre", "release_year", "rating",
        "runtime", "popularity", "language"
    ]

    for column in columns_with_missing:
        mask = rng.random(record_count) < missing_rate
        df.loc[mask, column] = np.nan

    # Introduce inconsistent text formatting.
    df["genre"] = df["genre"].apply(
        lambda value: value.upper()
        if isinstance(value, str) and rng.random() < 0.15
        else value
    )

    # Introduce invalid runtime values.
    outlier_count = max(1, int(record_count * 0.001))
    outlier_indices = rng.choice(
        df.index,
        size=outlier_count,
        replace=False
    )
    df.loc[outlier_indices, "runtime"] = 1000

    # Add exact duplicate records.
    duplicate_count = int(record_count * duplicate_rate)

    if duplicate_count > 0:
        duplicates = df.sample(
            n=duplicate_count,
            random_state=random_seed
        )
        df = pd.concat([df, duplicates], ignore_index=True)

    return df
