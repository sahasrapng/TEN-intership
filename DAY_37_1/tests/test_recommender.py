import pandas as pd
import pytest

from src.recommender import MovieRecommender


@pytest.fixture
def sample_movies():
    return pd.DataFrame({
        "title": [
            "Space Journey",
            "Galaxy Mission",
            "Romantic Evening",
            "Space Adventure"
        ],
        "genre": [
            "Science Fiction",
            "Science Fiction",
            "Romance",
            "Adventure"
        ],
        "overview": [
            "A journey through distant galaxies",
            "An astronaut explores a distant galaxy",
            "A couple discovers love",
            "An exciting journey through space"
        ]
    })


def test_model_training(sample_movies):
    model = MovieRecommender().fit(sample_movies)

    assert model.movies is not None
    assert model.matrix.shape[0] == 4


def test_recommendations_returned(sample_movies):
    model = MovieRecommender().fit(sample_movies)

    results = model.recommend("Space Journey", 2)

    assert len(results) == 2
    assert "similarity" in results.columns
    assert "Space Journey" not in results["title"].values


def test_unknown_movie(sample_movies):
    model = MovieRecommender().fit(sample_movies)

    with pytest.raises(ValueError):
        model.recommend("Unknown Movie")


def test_empty_dataset():
    with pytest.raises(ValueError):
        MovieRecommender().fit(pd.DataFrame())


def test_invalid_recommendation_count(sample_movies):
    model = MovieRecommender().fit(sample_movies)

    with pytest.raises(ValueError):
        model.recommend("Space Journey", 0)


def test_missing_columns():
    data = pd.DataFrame({"title": ["Film"]})

    with pytest.raises(ValueError):
        MovieRecommender().fit(data)
