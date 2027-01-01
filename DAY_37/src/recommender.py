import pandas as pd
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity


MOVIE_COLUMNS = {
    "movie_id", "title", "genres", "overview", "release_year"
}
RATING_COLUMNS = {"user_id", "movie_id", "rating", "rating_date"}


def validate_data(movies, ratings):
    if not isinstance(movies, pd.DataFrame) or not isinstance(ratings, pd.DataFrame):
        raise ValueError("Movies and ratings must be pandas DataFrames.")

    missing_movies = MOVIE_COLUMNS - set(movies.columns)
    missing_ratings = RATING_COLUMNS - set(ratings.columns)

    if missing_movies:
        raise ValueError(f"Missing movie columns: {sorted(missing_movies)}")
    if missing_ratings:
        raise ValueError(f"Missing rating columns: {sorted(missing_ratings)}")
    if movies.empty:
        raise ValueError("Movie dataset cannot be empty.")
    if ratings.empty:
        raise ValueError("Rating dataset cannot be empty.")

    if movies["movie_id"].duplicated().any():
        raise ValueError("Movie IDs must be unique.")

    if movies[list(MOVIE_COLUMNS)].isnull().any().any():
        raise ValueError("Movie data contains missing values.")

    if ratings[list(RATING_COLUMNS)].isnull().any().any():
        raise ValueError("Rating data contains missing values.")

    if not ratings["rating"].between(0.5, 5.0).all():
        raise ValueError("Ratings must be between 0.5 and 5.0.")

    unknown_ids = set(ratings["movie_id"]) - set(movies["movie_id"])
    if unknown_ids:
        raise ValueError("Ratings contain movie IDs missing from the movie dataset.")

    return True


def build_recommender(movies, ratings):
    validate_data(movies, ratings)

    catalog = movies.copy().reset_index(drop=True)
    catalog["metadata"] = (
        catalog["genres"].astype(str).str.replace("|", " ", regex=False)
        + " "
        + catalog["overview"].astype(str)
    )

    vectorizer = TfidfVectorizer(
        stop_words="english",
        max_features=5000,
        ngram_range=(1, 2)
    )
    matrix = vectorizer.fit_transform(catalog["metadata"])

    stats = ratings.groupby("movie_id")["rating"].agg(
        average_rating="mean",
        rating_count="count"
    )

    catalog = catalog.join(stats, on="movie_id")
    catalog["average_rating"] = catalog["average_rating"].fillna(0.0)
    catalog["rating_count"] = catalog["rating_count"].fillna(0).astype(int)

    return {
        "catalog": catalog,
        "matrix": matrix,
        "vectorizer": vectorizer
    }


def recommend_movies(model, movie_title, top_n=10):
    if not isinstance(top_n, int) or isinstance(top_n, bool) or top_n <= 0:
        raise ValueError("top_n must be a positive integer.")

    if not isinstance(movie_title, str) or not movie_title.strip():
        raise ValueError("movie_title must be a non-empty string.")

    catalog = model["catalog"]
    matches = catalog.index[
        catalog["title"].str.casefold() == movie_title.strip().casefold()
    ].tolist()

    if not matches:
        raise ValueError(f"Movie not found: {movie_title}")

    movie_index = matches[0]
    similarities = cosine_similarity(
        model["matrix"][movie_index],
        model["matrix"]
    ).ravel()

    results = catalog.copy()
    results["similarity"] = similarities
    results = results.drop(index=movie_index)

    # Small popularity contribution helps distinguish equally similar movies.
    max_count = max(int(results["rating_count"].max()), 1)
    results["popularity_score"] = results["rating_count"] / max_count
    results["recommendation_score"] = (
        0.85 * results["similarity"]
        + 0.15 * results["popularity_score"]
    )

    return (
        results.sort_values(
            ["recommendation_score", "average_rating"],
            ascending=False
        )
        .head(top_n)
        [[
            "movie_id", "title", "genres", "release_year",
            "average_rating", "rating_count", "similarity",
            "recommendation_score"
        ]]
        .reset_index(drop=True)
    )
