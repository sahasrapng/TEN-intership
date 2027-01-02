import json
import sqlite3
import time
from pathlib import Path

from src.database import create_database
from src.data_generator import generate_tables
from src.sql_queries import execute_join_queries


def validate_settings(settings):
    required = [
        "record_count",
        "user_count",
        "ratings_per_movie",
        "random_seed",
        "database_path",
        "report_path",
        "query_limit",
        "batch_size"
    ]

    for key in required:
        if key not in settings:
            raise ValueError(f"Missing setting: {key}")

    for key in [
        "record_count",
        "user_count",
        "ratings_per_movie",
        "query_limit",
        "batch_size"
    ]:
        if (
            not isinstance(settings[key], int)
            or isinstance(settings[key], bool)
            or settings[key] <= 0
        ):
            raise ValueError(f"{key} must be a positive integer")

    return True


def get_table_counts(connection):
    tables = [
        "movies",
        "users",
        "genres",
        "movie_genres",
        "ratings",
        "watch_history"
    ]

    counts = {}

    for table in tables:
        # Table names come only from this fixed internal allowlist.
        counts[table] = connection.execute(
            f"SELECT COUNT(*) FROM {table}"
        ).fetchone()[0]

    return counts


def run_pipeline(settings):
    validate_settings(settings)

    database_path = Path(settings["database_path"])
    report_path = Path(settings["report_path"])

    database_path.parent.mkdir(parents=True, exist_ok=True)
    report_path.parent.mkdir(parents=True, exist_ok=True)

    # Start with a fresh database for reproducible runs.
    if database_path.exists():
        database_path.unlink()

    total_start = time.perf_counter()

    connection = create_database(database_path)

    try:
        generation_start = time.perf_counter()

        generate_tables(connection, settings)

        generation_seconds = time.perf_counter() - generation_start

        query_start = time.perf_counter()

        query_results = execute_join_queries(
            connection,
            settings["query_limit"]
        )

        query_seconds = time.perf_counter() - query_start

        counts = get_table_counts(connection)

        integrity = connection.execute(
            "PRAGMA integrity_check"
        ).fetchone()[0]

        total_seconds = time.perf_counter() - total_start

        report = {
            "configured_movie_records": settings["record_count"],
            "table_record_counts": counts,
            "total_database_records": sum(counts.values()),
            "query_results": query_results,
            "database_integrity": integrity,
            "timings_seconds": {
                "data_generation": round(generation_seconds, 4),
                "sql_queries": round(query_seconds, 4),
                "total": round(total_seconds, 4)
            }
        }

        with report_path.open("w", encoding="utf-8") as file:
            json.dump(report, file, indent=4)

        return report

    finally:
        connection.close()
