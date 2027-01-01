import pandas as pd
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.neighbors import NearestNeighbors


REQUIRED_COLUMNS = {"title", "genre", "overview"}


class MovieRecommender:
    def __init__(self):
        self.vectorizer = TfidfVectorizer(
            stop_words="english",
            max_features=10000,
            ngram_range=(1, 2)
        )
        self.model = NearestNeighbors(
            metric="cosine",
            algorithm="brute"
        )
        self.movies = None
        self.matrix = None

    def fit(self, movies):
        if not isinstance(movies, pd.DataFrame) or movies.empty:
            raise ValueError("Movie data must be a non-empty DataFrame.")

        missing = REQUIRED_COLUMNS - set(movies.columns)
        if missing:
            raise ValueError(f"Missing movie columns: {sorted(missing)}")

        data = movies.copy()

        for column in REQUIRED_COLUMNS:
            data[column] = data[column].fillna("").astype(str)

        if data["title"].str.strip().eq("").any():
            raise ValueError("Movie titles cannot be empty.")

        content = (
            data["genre"] + " " +
            data["overview"]
        ).str.strip()

        if content.eq("").all():
            raise ValueError("Movie descriptions and genres cannot all be empty.")

        self.matrix = self.vectorizer.fit_transform(content)
        self.model.fit(self.matrix)
        self.movies = data.reset_index(drop=True)

        return self

    def recommend(self, title, n_recommendations=5):
        if self.movies is None:
            raise RuntimeError("Fit the recommender before requesting recommendations.")

        if not isinstance(title, str) or not title.strip():
            raise ValueError("A non-empty movie title is required.")

        if (
            not isinstance(n_recommendations, int)
            or isinstance(n_recommendations, bool)
            or n_recommendations <= 0
        ):
            raise ValueError("n_recommendations must be a positive integer.")

        matches = self.movies.index[
            self.movies["title"].str.casefold() == title.strip().casefold()
        ].tolist()

        if not matches:
            raise ValueError(f"Movie not found: {title}")

        movie_index = matches[0]
        count = min(n_recommendations + 1, len(self.movies))

        distances, indices = self.model.kneighbors(
            self.matrix[movie_index],
            n_neighbors=count
        )

        results = []
        for distance, index in zip(distances[0], indices[0]):
            if index == movie_index:
                continue

            movie = self.movies.iloc[index].to_dict()
            movie["similarity"] = round(1 - float(distance), 4)
            results.append(movie)

            if len(results) == n_recommendations:
                break

        return pd.DataFrame(results)
