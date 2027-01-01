from pathlib import Path

import numpy as np
import pandas as pd


GENRES = [
    "Action", "Adventure", "Comedy", "Drama", "Fantasy",
    "Horror", "Romance", "Science Fiction", "Thriller",
    "Animation", "Mystery", "Documentary"
]

WORDS = [
    "Silent", "Golden", "Hidden", "Last", "Lost", "Beyond",
    "Midnight", "Crimson", "Forgotten", "Infinite", "Broken",
    "Secret", "Rising", "Dark", "Eternal"
]


def generate_movies(record_count, random_seed=42):
    if not isinstance(record_count, int) or record_count <= 0:
        raise ValueError("record_count must be a positive integer.")

    rng = np.random.default_rng(random_seed)

    first_words = rng.choice(WORDS, size=record_count)
    second_words = rng.choice(WORDS, size=record_count)

    titles = [
        f"{first} {second} {index + 1}"
        for index, (first, second) in enumerate(zip(first_words, second_words))
    ]

    genre_values = rng.choice(GENRES, size=record_count)
    years = rng.integers(1970, 2027, size=record_count)
    ratings = np.round(rng.uniform(1.0, 10.0, size=record_count), 1)
    popularity = np.round(rng.uniform(0, 100, size=record_count), 2)

    descriptions = [
        f"A {genre.lower()} movie exploring "
        f"{first.lower()} and {second.lower()} themes."
        for genre, first, second in zip(
            genre_values, first_words, second_words
        )
    ]

    data = pd.DataFrame({
        "movie_id": np.arange(1, record_count + 1),
        "title": titles,
        "genre": genre_values,
        "overview": descriptions,
        "release_year": years,
        "rating": ratings,
        "popularity": popularity
    })

    return data


def save_movies(data, output_file):
    if data.empty:
        raise ValueError("Cannot save an empty movie dataset.")

    output_path = Path(output_file)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    data.to_csv(output_path, index=False)
    return output_path
