import sqlite3
import pytest
from database import (
    create_database,
    populate_database,
    execute_join_queries,
    get_table_counts
)

@pytest.fixture
def database():
    connection = sqlite3.connect(":memory:")

    create_database(connection)
    populate_database(connection, 100, 25)

    yield connection

    connection.close()


def test_database_tables(database):
    counts = get_table_counts(database)

    assert counts["products"] == 100
    assert counts["categories"] == 100
    assert counts["inventory"] == 190


def test_inner_join(database):
    results = execute_join_queries(database)

    assert results["inner_join"]["rows_returned"] == 100


def test_left_outer_join(database):
    results = execute_join_queries(database)

    assert results["left_outer_join"]["rows_returned"] == 100


def test_right_outer_join(database):
    results = execute_join_queries(database)

    assert results["right_outer_join"]["rows_returned"] == 190


def test_full_outer_join(database):
    results = execute_join_queries(database)

    assert results["full_outer_join"]["rows_returned"] == 200


def test_join_timings(database):
    results = execute_join_queries(database)

    for result in results.values():
        assert result["execution_time_seconds"] >= 0


def test_invalid_record_count():
    connection = sqlite3.connect(":memory:")

    create_database(connection)

    with pytest.raises(ValueError):
        populate_database(connection, 0, 100)

    connection.close()


def test_invalid_batch_size():
    connection = sqlite3.connect(":memory:")

    create_database(connection)

    with pytest.raises(ValueError):
        populate_database(connection, 100, 0)

    connection.close()


def test_empty_tables():
    connection = sqlite3.connect(":memory:")

    create_database(connection)

    results = execute_join_queries(connection)

    for result in results.values():
        assert result["rows_returned"] == 0

    connection.close()
