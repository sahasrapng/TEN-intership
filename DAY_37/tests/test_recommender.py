import pandas as pd
import pytest

from src.recommender import (
    validate_data,
    build_recommender,
    recommend_movies
)


@pytest.fixture
def sample_data():
    movies = pd.DataFrame([
        {
            "movie_id": 1,
            "title": "Space Adventure",
            "genres": "Science Fiction|Adventure",
            "overview": "A journey through space.",
            "release_year": 2022
        },
        {
            "movie_id": 2,
            "title": "Galaxy Journey",
            "genres": "Science Fiction|Adventure",
            "overview": "An adventure across the galaxy.",
            "release_year": 2023
        },
        {
            "movie_id": 3,
            "title": "Funny Neighbours",
            "genres": "Comedy",
            "overview": "Neighbours get into funny situations.",
            "release_year": 2021
        }
    ])

    ratings = pd.DataFrame([
        {"user_id": 1, "movie_id": 1, "rating": 4.5, "rating_date": "2025-01-01"},
        {"user_id": 2, "movie_id": 2, "rating": 4.0, "rating_date": "2025-01-02"},
        {"user_id": 3, "movie_id": 3, "rating": 3.5, "rating_date": "2025-01-03"}
    ])

    return movies, ratings


def test_valid_data(sample_data):
    movies, ratings = sample_data
    assert validate_data(movies, ratings)


def test_missing_movie_column(sample_data):
    movies, ratings = sample_data
    movies = movies.drop(columns=["genres"])

    with pytest.raises(ValueError, match="Missing movie columns"):
        validate_data(movies, ratings)


def test_empty_movies(sample_data):
    movies, ratings = sample_data

    with pytest.raises(ValueError, match="cannot be empty"):
        validate_data(movies.iloc[0:0], ratings)


def test_invalid_rating(sample_data):
    movies, ratings = sample_data
    ratings.loc[0, "rating"] = 6.0

    with pytest.raises(ValueError, match="between"):
        validate_data(movies, ratings)


def test_unknown_movie_id(sample_data):
    movies, ratings = sample_data
    ratings.loc[0, "movie_id"] = 999

    with pytest.raises(ValueError, match="missing"):
        validate_data(movies, ratings)


def test_recommendations_exclude_selected_movie(sample_data):
    movies, ratings = sample_data
    model = build_recommender(movies, ratings)

    results = recommend_movies(model, "Space Adventure", top_n=2)

    assert len(results) == 2
    assert "Space Adventure" not in results["title"].tolist()


def test_unknown_title(sample_data):
    movies, ratings = sample_data
    model = build_recommender(movies, ratings)

    with pytest.raises(ValueError, match="Movie not found"):
        recommend_movies(model, "Unknown Movie")


def test_invalid_top_n(sample_data):
    movies, ratings = sample_data
    model = build_recommender(movies, ratings)

    with pytest.raises(ValueError, match="positive integer"):
        recommend_movies(model, "Space Adventure", top_n=0)
