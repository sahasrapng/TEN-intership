import pytest

from src.data_generator import generate_movies, generate_ratings


def test_movie_record_count():
    movies = generate_movies(100, random_seed=42)
    assert len(movies) == 100
    assert movies["movie_id"].is_unique


def test_rating_record_count():
    ratings = generate_ratings(
        500, 100, 50, random_seed=42
    )
    assert len(ratings) == 500
    assert ratings["rating_id"].is_unique


def test_ratings_are_in_valid_range():
    ratings = generate_ratings(500, 100, 50)
    assert ratings["rating"].between(1.0, 5.0).all()


def test_invalid_movie_count():
    with pytest.raises(ValueError):
        generate_movies(0)


def test_invalid_rating_count():
    with pytest.raises(ValueError):
        generate_ratings(0, 100, 50)


def test_invalid_date_range():
    with pytest.raises(ValueError, match="on or before"):
        generate_ratings(
            100, 20, 10,
            start_date="2026-01-01",
            end_date="2025-01-01"
        )


def test_reproducible_generation():
    first = generate_movies(20, random_seed=42)
    second = generate_movies(20, random_seed=42)

    assert first.equals(second)
