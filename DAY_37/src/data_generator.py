from pathlib import Path

import numpy as np
import pandas as pd


GENRES = [
    "Action", "Adventure", "Animation", "Comedy", "Crime",
    "Drama", "Fantasy", "Horror", "Mystery", "Romance",
    "Science Fiction", "Thriller"
]


def generate_movies(movie_count, random_seed=42):
    if isinstance(movie_count, bool) or not isinstance(movie_count, int):
        raise ValueError("movie_count must be an integer.")
    if movie_count <= 0:
        raise ValueError("movie_count must be positive.")

    rng = np.random.default_rng(random_seed)
    rows = []

    for movie_id in range(1, movie_count + 1):
        genre_count = int(rng.integers(1, 4))
        selected = rng.choice(GENRES, size=genre_count, replace=False)
        genres = "|".join(sorted(selected))

        rows.append({
            "movie_id": movie_id,
            "title": f"Movie {movie_id:05d}",
            "genres": genres,
            "overview": (
                f"A {selected[0].lower()} story with "
                f"{selected[-1].lower()} themes and characters."
            ),
            "release_year": int(rng.integers(1980, 2027))
        })

    return pd.DataFrame(rows)


def generate_ratings(record_count, movie_count, user_count, random_seed=42,
                     start_date="2022-01-01", end_date="2026-12-31"):
    for name, value in (
        ("record_count", record_count),
        ("movie_count", movie_count),
        ("user_count", user_count)
    ):
        if isinstance(value, bool) or not isinstance(value, int) or value <= 0:
            raise ValueError(f"{name} must be a positive integer.")

    if movie_count <= 0 or user_count <= 0:
        raise ValueError("Movie and user counts must be positive.")

    start = pd.Timestamp(start_date)
    end = pd.Timestamp(end_date)

    if start > end:
        raise ValueError("start_date must be on or before end_date.")

    rng = np.random.default_rng(random_seed)
    date_range = (end - start).days

    offsets = (
        rng.integers(0, date_range + 1, size=record_count)
        if date_range > 0
        else np.zeros(record_count, dtype=int)
    )

    ratings = pd.DataFrame({
        "user_id": rng.integers(1, user_count + 1, size=record_count),
        "movie_id": rng.integers(1, movie_count + 1, size=record_count),
        "rating": np.round(rng.uniform(1.0, 5.0, size=record_count), 1),
        "rating_date": start + pd.to_timedelta(offsets, unit="D")
    })

    ratings.insert(
        0, "rating_id", np.arange(1, record_count + 1, dtype=np.int64)
    )
    return ratings


def save_dataset(movies, ratings, movies_path, ratings_path):
    movies_path = Path(movies_path)
    ratings_path = Path(ratings_path)

    movies_path.parent.mkdir(parents=True, exist_ok=True)
    ratings_path.parent.mkdir(parents=True, exist_ok=True)

    movies.to_csv(movies_path, index=False)
    ratings.to_csv(ratings_path, index=False)
