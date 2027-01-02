import pandas as pd
import pytest

from data_generator import generate_dirty_movies
from data_cleaning import (
    validate_data,
    inspect_dirty_data,
    clean_movie_data
)


@pytest.fixture
def sample_data():
    return pd.DataFrame({
        "movie_id": [1, 2, 3, 4],
        "title": ["Movie A", "Movie B", "Movie C", "Movie D"],
        "genre": ["ACTION", None, "Comedy", "Drama"],
        "release_year": [2020, None, 2022, 2021],
        "rating": [8.5, None, 7.5, 9.0],
        "runtime": [120, 130, None, 110],
        "popularity": [80, 70, None, 90],
        "vote_count": [100, 200, 300, 400],
        "language": ["ENGLISH", None, "TELUGU", "HINDI"]
    })


def test_generate_130000_records():
    df = generate_dirty_movies(130000)
    assert len(df) >= 130000


def test_generator_rejects_zero_records():
    with pytest.raises(ValueError):
        generate_dirty_movies(0)


def test_generator_rejects_invalid_missing_rate():
    with pytest.raises(ValueError):
        generate_dirty_movies(100, missing_rate=1.5)


def test_validate_data(sample_data):
    assert validate_data(sample_data) is True


def test_validate_rejects_empty_data():
    with pytest.raises(ValueError):
        validate_data(pd.DataFrame())


def test_validate_rejects_missing_columns(sample_data):
    df = sample_data.drop(columns=["rating"])

    with pytest.raises(ValueError):
        validate_data(df)


def test_validate_rejects_missing_movie_id(sample_data):
    sample_data.loc[0, "movie_id"] = None

    with pytest.raises(ValueError):
        validate_data(sample_data)


def test_inspection_counts_missing_values(sample_data):
    report = inspect_dirty_data(sample_data)

    assert report["missing_values"]["genre"] == 1
    assert report["record_count"] == 4


def test_inspection_calculates_standard_deviation(sample_data):
    report = inspect_dirty_data(sample_data)

    assert "rating" in report["standard_deviation"]
    assert report["standard_deviation"]["rating"] is not None


def test_forward_fill(sample_data):
    cleaned = clean_movie_data(sample_data, "forward")

    assert cleaned["genre"].isna().sum() == 0


def test_backward_fill(sample_data):
    cleaned = clean_movie_data(sample_data, "backward")

    assert cleaned["genre"].isna().sum() == 0


def test_both_fill_strategies(sample_data):
    cleaned = clean_movie_data(sample_data, "both")

    assert cleaned.isna().sum().sum() == 0


def test_invalid_fill_strategy(sample_data):
    with pytest.raises(ValueError):
        clean_movie_data(sample_data, "random")


def test_duplicate_rows_removed(sample_data):
    duplicated = pd.concat(
        [sample_data, sample_data.iloc[[0]]],
        ignore_index=True
    )

    cleaned = clean_movie_data(duplicated)

    assert not cleaned.duplicated().any()


def test_runtime_outliers_corrected(sample_data):
    sample_data.loc[0, "runtime"] = 1000

    cleaned = clean_movie_data(sample_data)

    assert cleaned["runtime"].max() <= 600


def test_rating_outliers_corrected(sample_data):
    sample_data.loc[0, "rating"] = 15

    cleaned = clean_movie_data(sample_data)

    assert cleaned["rating"].max() <= 10


def test_text_standardization(sample_data):
    cleaned = clean_movie_data(sample_data)

    assert "Action" in cleaned["genre"].values


def test_invalid_input_type():
    with pytest.raises(TypeError):
        validate_data(["not", "a", "dataframe"])
