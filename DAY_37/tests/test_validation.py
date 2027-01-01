import pytest

from src.validation import validate_config


def valid_config():
    return {
        "record_count": 125000,
        "movie_count": 5000,
        "user_count": 20000,
        "random_seed": 42,
        "start_date": "2022-01-01",
        "end_date": "2026-12-31",
        "movies_file": "data/movies.csv",
        "ratings_file": "data/ratings.csv",
        "performance_file": "reports/performance.json"
    }


def test_valid_config():
    assert validate_config(valid_config()) is True


def test_missing_key():
    config = valid_config()
    del config["record_count"]

    with pytest.raises(ValueError, match="Missing configuration"):
        validate_config(config)


def test_zero_record_count():
    config = valid_config()
    config["record_count"] = 0

    with pytest.raises(ValueError, match="positive integer"):
        validate_config(config)


def test_movie_count_exceeds_records():
    config = valid_config()
    config["movie_count"] = 130000

    with pytest.raises(ValueError, match="cannot exceed"):
        validate_config(config)


def test_invalid_date():
    config = valid_config()
    config["start_date"] = "not-a-date"

    with pytest.raises(ValueError, match="YYYY-MM-DD"):
        validate_config(config)


def test_start_date_after_end_date():
    config = valid_config()
    config["start_date"] = "2027-01-01"

    with pytest.raises(ValueError, match="on or before"):
        validate_config(config)
