import sqlite3
import pytest

from src.sql_database import create_database
from src.sql_pipeline import (
    validate_config,
    generate_companies,
    generate_jobs,
    generate_applications,
    execute_join_benchmarks
)


@pytest.fixture
def database(tmp_path):
    connection = create_database(
        tmp_path / "test_jobs.db"
    )

    config = {
        "jobs_records": 100,
        "applications_records": 200,
        "companies_records": 10,
        "batch_size": 25
    }

    cursor = connection.cursor()

    generate_companies(
        cursor, config["companies_records"]
    )

    generate_jobs(cursor, config)
    generate_applications(cursor, config)

    connection.commit()

    yield connection

    connection.close()


def test_database_tables(database):
    tables = database.execute("""
        SELECT name FROM sqlite_master
        WHERE type = 'table'
    """).fetchall()

    names = [table[0] for table in tables]

    assert "jobs" in names
    assert "companies" in names
    assert "applications" in names


def test_multi_record_generation(database):
    assert database.execute(
        "SELECT COUNT(*) FROM jobs"
    ).fetchone()[0] == 100

    assert database.execute(
        "SELECT COUNT(*) FROM applications"
    ).fetchone()[0] == 200


def test_inner_join(database):
    result = database.execute("""
        SELECT COUNT(*)
        FROM jobs j
        INNER JOIN applications a
        ON j.job_id = a.job_id
    """).fetchone()[0]

    assert result > 0


def test_left_outer_join(database):
    result = database.execute("""
        SELECT COUNT(*)
        FROM jobs j
        LEFT JOIN applications a
        ON j.job_id = a.job_id
    """).fetchone()[0]

    assert result >= 100


def test_right_outer_join(database):
    result = database.execute("""
        SELECT COUNT(*)
        FROM applications a
        LEFT JOIN jobs j
        ON a.job_id = j.job_id
    """).fetchone()[0]

    assert result == 200


def test_full_outer_join(database):
    result = database.execute("""
        SELECT COUNT(*)
        FROM jobs j
        FULL OUTER JOIN applications a
        ON j.job_id = a.job_id
    """).fetchone()[0]

    assert result >= 200


def test_unmatched_applications(database):
    result = database.execute("""
        SELECT COUNT(*)
        FROM applications a
        LEFT JOIN jobs j
        ON a.job_id = j.job_id
        WHERE j.job_id IS NULL
    """).fetchone()[0]

    assert result > 0


def test_indexes_exist(database):
    indexes = database.execute("""
        SELECT name FROM sqlite_master
        WHERE type = 'index'
    """).fetchall()

    names = [item[0] for item in indexes]

    assert "idx_jobs_company" in names
    assert "idx_applications_job" in names


def test_join_benchmark(database):
    results = execute_join_benchmarks(database, 90)

    assert len(results) == 4

    for result in results.values():
        assert result["result_rows"] >= 0
        assert result["execution_time_seconds"] >= 0


def test_invalid_configuration():
    with pytest.raises(ValueError):
        validate_config({
            "jobs_records": -100
        })


def test_missing_configuration():
    with pytest.raises(ValueError):
        validate_config({})


def test_benchmark_larger_than_dataset():
    config = {
        "database": "test.db",
        "jobs_records": 100,
        "applications_records": 100,
        "companies_records": 10,
        "benchmark_records": 200,
        "batch_size": 10,
        "performance_file": "report.json"
    }

    with pytest.raises(ValueError):
        validate_config(config)
