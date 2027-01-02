import sqlite3
from pathlib import Path


def create_database(database_path):
    path = Path(database_path)
    path.parent.mkdir(parents=True, exist_ok=True)

    connection = sqlite3.connect(str(path))
    connection.execute("PRAGMA foreign_keys = ON")
    connection.execute("PRAGMA journal_mode = WAL")
    connection.execute("PRAGMA synchronous = NORMAL")

    connection.executescript("""
        CREATE TABLE IF NOT EXISTS movies (
            movie_id INTEGER PRIMARY KEY,
            title TEXT NOT NULL,
            release_year INTEGER NOT NULL,
            popularity REAL NOT NULL
        );

        CREATE TABLE IF NOT EXISTS users (
            user_id INTEGER PRIMARY KEY,
            email TEXT NOT NULL UNIQUE,
            age INTEGER NOT NULL
        );

        CREATE TABLE IF NOT EXISTS genres (
            genre_id INTEGER PRIMARY KEY,
            genre_name TEXT NOT NULL UNIQUE
        );

        CREATE TABLE IF NOT EXISTS movie_genres (
            movie_id INTEGER NOT NULL,
            genre_id INTEGER NOT NULL,
            PRIMARY KEY (movie_id, genre_id),
            FOREIGN KEY (movie_id) REFERENCES movies(movie_id),
            FOREIGN KEY (genre_id) REFERENCES genres(genre_id)
        );

        CREATE TABLE IF NOT EXISTS ratings (
            rating_id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            movie_id INTEGER NOT NULL,
            rating REAL NOT NULL,
            FOREIGN KEY (user_id) REFERENCES users(user_id),
            FOREIGN KEY (movie_id) REFERENCES movies(movie_id)
        );

        CREATE TABLE IF NOT EXISTS watch_history (
            history_id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            movie_id INTEGER NOT NULL,
            watch_minutes INTEGER NOT NULL,
            FOREIGN KEY (user_id) REFERENCES users(user_id),
            FOREIGN KEY (movie_id) REFERENCES movies(movie_id)
        );
    """)

    connection.executescript("""
        CREATE INDEX IF NOT EXISTS idx_ratings_movie
        ON ratings(movie_id);

        CREATE INDEX IF NOT EXISTS idx_ratings_user
        ON ratings(user_id);

        CREATE INDEX IF NOT EXISTS idx_history_movie
        ON watch_history(movie_id);

        CREATE INDEX IF NOT EXISTS idx_history_user
        ON watch_history(user_id);

        CREATE INDEX IF NOT EXISTS idx_movie_genres_genre
        ON movie_genres(genre_id);
    """)

    return connection
