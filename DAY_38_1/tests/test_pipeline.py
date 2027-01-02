import json

import pytest

from src.database import create_database
from src.data_generator import generate_tables
from src.pipeline import (
    validate_settings,
    get_table_counts,
    run_pipeline
)
from src.sql_queries import execute_join_queries


@pytest.fixture
def small_settings(tmp_path):
    return {
        "record_count": 20,
        "user_count": 15,
        "ratings_per_movie": 3,
        "random_seed": 42,
        "database_path": str(tmp_path / "test.db"),
        "report_path": str(tmp_path / "performance.json"),
        "query_limit": 10,
        "batch_size": 5
    }


def test_valid_settings(small_settings):
    assert validate_settings(small_settings) is True


def test_missing_setting_rejected(small_settings):
    del small_settings["record_count"]

    with pytest.raises(ValueError):
        validate_settings(small_settings)


def test_zero_records_rejected(small_settings):
    small_settings["record_count"] = 0

    with pytest.raises(ValueError):
        validate_settings(small_settings)


def test_boolean_record_count_rejected(small_settings):
    small_settings["record_count"] = True

    with pytest.raises(ValueError):
        validate_settings(small_settings)


def test_database_tables_created(small_settings):
    connection = create_database(small_settings["database_path"])

    tables = {
        row[0]
        for row in connection.execute(
            """
            SELECT name FROM sqlite_master
            WHERE type = 'table'
            """
        ).fetchall()
    }

    connection.close()

    assert {
        "movies",
        "users",
        "genres",
        "movie_genres",
        "ratings",
        "watch_history"
    }.issubset(tables)


def test_data_generation_counts(small_settings):
    connection = create_database(small_settings["database_path"])

    try:
        generate_tables(connection, small_settings)
        counts = get_table_counts(connection)

        assert counts["movies"] == 20
        assert counts["users"] == 15
        assert counts["ratings"] == 60
        assert counts["watch_history"] == 60
        assert counts["genres"] == 8

    finally:
        connection.close()


def test_all_join_queries_execute(small_settings):
    connection = create_database(small_settings["database_path"])

    try:
        generate_tables(connection, small_settings)

        results = execute_join_queries(connection, 10)

        assert "inner_join" in results
        assert "left_outer_join" in results
        assert "right_outer_join" in results
        assert "full_outer_join" in results

    finally:
        connection.close()


def test_invalid_query_limit_rejected(small_settings):
    connection = create_database(small_settings["database_path"])

    try:
        with pytest.raises(ValueError):
            execute_join_queries(connection, 0)
    finally:
        connection.close()


def test_left_join_includes_unmatched_movies(tmp_path):
    connection = create_database(tmp_path / "left.db")

    try:
        connection.execute(
            """
            INSERT INTO movies
            VALUES (1, 'Unrated Movie', 2025, 50)
            """
        )

        rows = connection.execute(
            """
            SELECT m.movie_id, r.rating
            FROM movies AS m
            LEFT JOIN ratings AS r
                ON m.movie_id = r.movie_id
            """
        ).fetchall()

        assert rows == [(1, None)]

    finally:
        connection.close()


def test_full_join_emulation_includes_unmatched_rows(tmp_path):
    connection = create_database(tmp_path / "full.db")

    try:
        connection.execute(
            "INSERT INTO movies VALUES (1, 'Movie A', 2025, 50)"
        )

        connection.execute(
            "INSERT INTO users VALUES (1, 'user@example.test', 25)"
        )

        # Create an unmatched rating by disabling FK enforcement
        # on this dedicated test connection.
        connection.execute("PRAGMA foreign_keys = OFF")
        connection.execute(
            "INSERT INTO ratings (user_id, movie_id, rating) "
            "VALUES (1, 999, 8.5)"
        )

        rows = connection.execute("""
            SELECT m.movie_id, r.movie_id
            FROM movies AS m
            LEFT JOIN ratings AS r
                ON m.movie_id = r.movie_id

            UNION ALL

            SELECT m.movie_id, r.movie_id
            FROM ratings AS r
            LEFT JOIN movies AS m
                ON m.movie_id = r.movie_id
            WHERE m.movie_id IS NULL
        """).fetchall()

        assert (1, None) in rows
        assert (None, 999) in rows

    finally:
        connection.close()


def test_pipeline_creates_report(small_settings):
    report = run_pipeline(small_settings)

    report_path = small_settings["report_path"]

    with open(report_path, encoding="utf-8") as file:
        saved_report = json.load(file)

    assert saved_report["configured_movie_records"] == 20
    assert saved_report["database_integrity"] == "ok"
    assert "inner_join" in saved_report["query_results"]
    assert report["timings_seconds"]["total"] >= 0


def test_batch_generation_handles_partial_batch(small_settings):
    small_settings["record_count"] = 12
    small_settings["batch_size"] = 5

    connection = create_database(small_settings["database_path"])

    try:
        generate_tables(connection, small_settings)
        counts = get_table_counts(connection)

        assert counts["movies"] == 12
        assert counts["ratings"] == 36

    finally:
        connection.close()
