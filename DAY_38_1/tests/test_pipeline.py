
import sqlite3

import pytest

from config import load_settings
from data_generator import generate_data
from sql_database import create_database
from sql_pipeline import run_pipeline, execute_join_queries


def test_valid_settings():
    settings = load_settings()
    assert settings["record_count"] > 0


def test_missing_setting_rejected(tmp_path):
    config_file = tmp_path / "settings.json"
    config_file.write_text('{"random_seed": 42}', encoding="utf-8")

    with pytest.raises((ValueError, KeyError)):
        load_settings(config_file)


def test_zero_records_rejected():
    with pytest.raises(ValueError):
        generate_data(0, seed=42)


def test_boolean_record_count_rejected():
    with pytest.raises(ValueError):
        generate_data(True, seed=42)


def test_database_tables_created(tmp_path):
    connection = create_database(tmp_path / "test.db")

    try:
        tables = {
            row[0]
            for row in connection.execute(
                "SELECT name FROM sqlite_master WHERE type='table'"
            ).fetchall()
        }

        assert {"movies", "users", "ratings"}.issubset(tables)

    finally:
        connection.close()


def test_data_generation_counts():
    movies, users, ratings = generate_data(100, seed=42)

    assert len(movies) == 100
    assert len(users) > 0
    assert len(ratings) > 0


def test_all_join_queries_execute(tmp_path):
    connection = create_database(tmp_path / "joins.db")

    try:
        results = execute_join_queries(connection, limit=10)

        assert isinstance(results, dict)
        assert len(results) > 0

    finally:
        connection.close()


def test_invalid_query_limit_rejected(tmp_path):
    connection = create_database(tmp_path / "limit.db")

    try:
        with pytest.raises(ValueError):
            execute_join_queries(connection, limit=0)

        with pytest.raises(ValueError):
            execute_join_queries(connection, limit=-1)

    finally:
        connection.close()


def test_left_join_includes_unmatched_movies(tmp_path):
    connection = create_database(tmp_path / "left.db")

    try:
        connection.execute(
            "INSERT INTO movies VALUES (1, 'Movie A', 2025, 50)"
        )

        connection.commit()

        rows = connection.execute("""
            SELECT m.movie_id, m.title, r.rating
            FROM movies m
            LEFT JOIN ratings r
                ON m.movie_id = r.movie_id
        """).fetchall()

        assert len(rows) == 1
        assert rows[0][0] == 1
        assert rows[0][2] is None

    finally:
        connection.close()


def test_full_join_emulation_includes_unmatched_rows(tmp_path):
    connection = create_database(tmp_path / "full.db")

    try:
        # Disable foreign keys before starting a transaction.
        connection.execute("PRAGMA foreign_keys = OFF")

        assert connection.execute(
            "PRAGMA foreign_keys"
        ).fetchone()[0] == 0

        connection.execute(
            "INSERT INTO movies VALUES (1, 'Movie A', 2025, 50)"
        )

        connection.execute(
            "INSERT INTO users VALUES (1, 'user@example.test', 25)"
        )

        # Insert a rating that references a non-existent movie.
        connection.execute(
            """
            INSERT INTO ratings (user_id, movie_id, rating)
            VALUES (1, 999, 8.5)
            """
        )

        connection.commit()

        rows = connection.execute("""
            SELECT
                m.movie_id,
                m.title,
                r.user_id,
                r.rating
            FROM movies m
            LEFT JOIN ratings r
                ON m.movie_id = r.movie_id

            UNION ALL

            SELECT
                m.movie_id,
                m.title,
                r.user_id,
                r.rating
            FROM ratings r
            LEFT JOIN movies m
                ON m.movie_id = r.movie_id
            WHERE m.movie_id IS NULL
        """).fetchall()

        assert len(rows) == 2

        # Matched/unmatched movie-side result.
        assert any(row[0] == 1 for row in rows)

        # Unmatched rating-side result.
        assert any(
            row[0] is None and row[2] == 1 and row[3] == 8.5
            for row in rows
        )

    finally:
        connection.close()


def test_pipeline_creates_report(tmp_path):
    settings = {
        "record_count": 100,
        "random_seed": 42,
        "batch_size": 25,
        "data_directory": str(tmp_path / "data"),
        "report_directory": str(tmp_path / "reports"),
        "database_file": str(tmp_path / "test.db")
    }

    report = run_pipeline(settings)

    assert report is not None
    assert (tmp_path / "reports").exists()


def test_batch_generation_handles_partial_batch():
    movies, users, ratings = generate_data(103, seed=42)

    assert len(movies) == 103
    assert len(users) > 0
    assert len(ratings) > 0
