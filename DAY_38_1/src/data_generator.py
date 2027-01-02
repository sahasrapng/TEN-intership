import numpy as np
import sqlite3


def generate_tables(connection, settings):
    movie_count = settings["record_count"]
    user_count = settings["user_count"]
    ratings_per_movie = settings["ratings_per_movie"]
    seed = settings["random_seed"]

    if movie_count <= 0 or user_count <= 0:
        raise ValueError("Movie and user counts must be positive")

    if ratings_per_movie <= 0:
        raise ValueError("ratings_per_movie must be positive")

    rng = np.random.default_rng(seed)

    genres = [
        "Action", "Comedy", "Drama", "Thriller",
        "Romance", "Sci-Fi", "Animation", "Horror"
    ]

    connection.execute("BEGIN")

    try:
        connection.executemany(
            "INSERT INTO genres (genre_id, genre_name) VALUES (?, ?)",
            [(i + 1, name) for i, name in enumerate(genres)]
        )

        users = [
            (i, f"user_{i}@example.test", int(rng.integers(18, 70)))
            for i in range(1, user_count + 1)
        ]

        connection.executemany(
            """
            INSERT INTO users (user_id, email, age)
            VALUES (?, ?, ?)
            """,
            users
        )

        movie_batch = []
        movie_genre_batch = []
        rating_batch = []
        history_batch = []

        for movie_id in range(1, movie_count + 1):
            movie_batch.append((
                movie_id,
                f"Movie {movie_id}",
                int(rng.integers(1980, 2027)),
                float(round(rng.uniform(1, 10), 2))
            ))

            genre_id = int(rng.integers(1, len(genres) + 1))

            movie_genre_batch.append((movie_id, genre_id))

            # Create multiple ratings per movie.
            for _ in range(ratings_per_movie):
                user_id = int(rng.integers(1, user_count + 1))
                rating = float(round(rng.uniform(1, 10), 2))

                rating_batch.append((
                    user_id,
                    movie_id,
                    rating
                ))

                history_batch.append((
                    user_id,
                    movie_id,
                    int(rng.integers(1, 1000))
                ))

            if len(movie_batch) >= settings["batch_size"]:
                _insert_batch(
                    connection,
                    movie_batch,
                    movie_genre_batch,
                    rating_batch,
                    history_batch
                )

                movie_batch.clear()
                movie_genre_batch.clear()
                rating_batch.clear()
                history_batch.clear()

        _insert_batch(
            connection,
            movie_batch,
            movie_genre_batch,
            rating_batch,
            history_batch
        )

        connection.commit()

    except Exception:
        connection.rollback()
        raise


def _insert_batch(
    connection,
    movies,
    movie_genres,
    ratings,
    history
):
    if movies:
        connection.executemany(
            """
            INSERT INTO movies
            (movie_id, title, release_year, popularity)
            VALUES (?, ?, ?, ?)
            """,
            movies
        )

    if movie_genres:
        connection.executemany(
            """
            INSERT INTO movie_genres (movie_id, genre_id)
            VALUES (?, ?)
            """,
            movie_genres
        )

    if ratings:
        connection.executemany(
            """
            INSERT INTO ratings (user_id, movie_id, rating)
            VALUES (?, ?, ?)
            """,
            ratings
        )

    if history:
        connection.executemany(
            """
            INSERT INTO watch_history
            (user_id, movie_id, watch_minutes)
            VALUES (?, ?, ?)
            """,
            history
        )
