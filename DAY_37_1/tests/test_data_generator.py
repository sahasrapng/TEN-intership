import pytest

from src.data_generator import generate_movies


def test_generate_expected_records():
    data = generate_movies(100, 42)

    assert len(data) == 100
    assert data["movie_id"].is_unique


def test_required_columns():
    data = generate_movies(10)

    expected = {
        "movie_id", "title", "genre", "overview",
        "release_year", "rating", "popularity"
    }

    assert expected.issubset(data.columns)


def test_reproducible_data():
    first = generate_movies(20, 42)
    second = generate_movies(20, 42)

    assert first.equals(second)


def test_invalid_record_count():
    with pytest.raises(ValueError):
        generate_movies(0)
