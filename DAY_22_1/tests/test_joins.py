
"""Automated tests for SQL joins."""

import pytest

from src.database import get_connection, create_tables
from src.data_generator import generate_data
from src.queries import (
    execute_join,
    run_all_joins,
    get_table_counts,
    explain_query
)


@pytest.fixture
def setup_database(tmp_path):
    config = {
        "database_path": str(tmp_path / "test.db"),
        "students_count": 100,
        "courses_count": 10,
        "attendance_records": 50000,
        "large_scale_records": 2000000,
        "batch_size": 1000,
        "random_seed": 42
    }

    connection = get_connection(config["database_path"])

    create_tables(connection)

    generate_data(
        connection,
        config,
        record_count=50000
    )

    yield connection

    connection.close()



def test_table_count_api_uses_fixed_tables(setup_database):
    counts = get_table_counts(setup_database)

    assert list(counts.keys()) == [
        "students",
        "courses",
        "enrollments",
        "attendance"
    ]



def test_inner_join(setup_database):
    result = execute_join(
        setup_database,
        "inner_join"
    )

    assert result["records_returned"] > 0


def test_left_outer_join(setup_database):
    result = execute_join(
        setup_database,
        "left_outer_join"
    )

    assert result["records_returned"] >= 100


def test_right_outer_join(setup_database):
    result = execute_join(
        setup_database,
        "right_outer_join"
    )

    assert result["records_returned"] == 50000


def test_full_outer_join(setup_database):
    result = execute_join(
        setup_database,
        "full_outer_join"
    )

    assert result["records_returned"] >= 50000


def test_enrollment_join(setup_database):
    result = execute_join(
        setup_database,
        "enrollment_join"
    )

    assert result["records_returned"] == 100


def test_missing_attendance_query(setup_database):
    result = execute_join(
        setup_database,
        "missing_attendance"
    )

    assert result["records_returned"] >= 0


def test_unmatched_attendance_query(setup_database):
    result = execute_join(
        setup_database,
        "unmatched_attendance"
    )

    assert result["records_returned"] >= 0


def test_unknown_query_fails(setup_database):
    with pytest.raises(ValueError):
        execute_join(
            setup_database,
            "invalid_join"
        )


def test_all_joins_execute(setup_database):
    results = run_all_joins(setup_database)

    assert len(results) == 7

    assert "inner_join" in results
    assert "left_outer_join" in results
    assert "right_outer_join" in results
    assert "full_outer_join" in results


def test_performance_metrics(setup_database):
    result = execute_join(
        setup_database,
        "inner_join"
    )

    assert result["execution_time_seconds"] >= 0
    assert result["records_per_second"] >= 0


def test_query_plan(setup_database):
    plan = explain_query(
        setup_database,
        "inner_join"
    )

    assert len(plan) > 0


def test_table_counts(setup_database):
    counts = get_table_counts(setup_database)

    assert set(counts) == {
        "students",
        "courses",
        "enrollments",
        "attendance"
    }


def test_indexes_exist(setup_database):
    cursor = setup_database.cursor()

    cursor.execute("""
        SELECT name
        FROM sqlite_master
        WHERE type = 'index'
    """)

    indexes = {
        row[0] for row in cursor.fetchall()
    }

    assert "idx_attendance_student" in indexes
    assert "idx_attendance_course" in indexes
    assert "idx_enrollment_student" in indexes


def test_parameterized_database_operations(setup_database):
    cursor = setup_database.cursor()

    cursor.execute(
        "SELECT COUNT(*) FROM students WHERE department = ?",
        ("CSE",)
    )

    assert cursor.fetchone()[0] >= 0


def test_empty_tables(setup_database):
    setup_database.execute("DELETE FROM attendance")
    setup_database.commit()

    result = execute_join(
        setup_database,
        "right_outer_join"
    )

    assert result["records_returned"] == 0

    full_result = execute_join(
        setup_database,
        "full_outer_join"
    )

    assert full_result["records_returned"] == 100


def test_invalid_table_names_are_not_accepted(setup_database):
    with pytest.raises(ValueError):
        get_table_counts(setup_database, ["students; DROP TABLE students"])


def test_database_foreign_keys_enabled(setup_database):
    cursor = setup_database.cursor()

    cursor.execute("PRAGMA foreign_keys")

    assert cursor.fetchone()[0] == 1
