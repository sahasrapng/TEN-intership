
import sqlite3

import pytest

from src.sql_database import create_database
from src.sql_pipeline import (
    execute_join_benchmarks,
    generate_records,
    run_sql_pipeline,
)


@pytest.fixture
def small_config(tmp_path):
    return {
        "database_file": str(tmp_path / "test.db"),
        "jobs_count": 100,
        "applications_count": 200,
        "companies_count": 10,
        "benchmark_records": 90,
        "batch_size": 50,
        "random_seed": 42,
        "performance_file": str(tmp_path / "performance.json"),
        "query_timeout_seconds": 60,
    }


def test_generate_records(small_config):
    companies, jobs, applications = generate_records(small_config)

    assert len(companies) == 10
    assert len(jobs) == 100
    assert len(applications) == 200


def test_reproducible_generation(small_config):
    first = generate_records(small_config)
    second = generate_records(small_config)

    assert first == second


def test_database_creation(small_config):
    connection = create_database(small_config)

    tables = {
        row[0]
        for row in connection.execute(
            "SELECT name FROM sqlite_master WHERE type='table'"
        )
    }

    assert {"companies", "jobs", "applications"}.issubset(tables)

    connection.close()


def test_join_benchmarks(small_config):
    report = run_sql_pipeline(small_config)

    assert report["jobs_processed"] == 100
    assert report["applications_processed"] == 200

    assert "inner_join" in report["join_results"]
    assert "left_join" in report["join_results"]
    assert "right_join" in report["join_results"]
    assert "full_outer_join" in report["join_results"]


def test_invalid_config(tmp_path):
    config = {
        "database_file": str(tmp_path / "test.db"),
        "jobs_count": 100,
        "applications_count": 200,
        "companies_count": 10,
        "benchmark_records": 200,
        "batch_size": 50,
        "random_seed": 42,
        "performance_file": str(tmp_path / "performance.json"),
    }

    with pytest.raises(ValueError):
        run_sql_pipeline(config)


def test_rejects_zero_batch_size(small_config):
    small_config["batch_size"] = 0

    with pytest.raises(ValueError):
        run_sql_pipeline(small_config)


def test_rejects_boolean_count(small_config):
    small_config["jobs_count"] = True

    with pytest.raises(ValueError):
        run_sql_pipeline(small_config)
