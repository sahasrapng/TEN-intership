
import sqlite3

import pytest

from src.sql_database import create_database
from src.sql_queries import JOIN_QUERIES


@pytest.fixture
def connection(tmp_path):
    config = {
        "record_count": 2000,
        "random_seed": 42,
        "customer_ratio": 5,
        "event_ratio": 100,
        "payment_percentage": 90,
        "orphan_booking_percentage": 1,
        "orphan_payment_percentage": 1,
        "database_file": str(tmp_path / "joins.db")
    }

    create_database(config)

    conn = sqlite3.connect(config["database_file"])

    yield conn

    conn.close()


def test_all_join_queries_exist():
    assert len(JOIN_QUERIES) == 4


def test_inner_join(connection):
    count = connection.execute(
        JOIN_QUERIES["inner_join"]
    ).fetchall()

    assert len(count) > 0
    assert len(count) <= 2000


def test_left_outer_join(connection):
    count = connection.execute(
        JOIN_QUERIES["left_outer_join"]
    ).fetchall()

    assert len(count) == 2000


def test_right_outer_join(connection):
    count = connection.execute(
        JOIN_QUERIES["right_outer_join"]
    ).fetchall()

    assert len(count) == 2000


def test_full_outer_join(connection):
    count = connection.execute(
        JOIN_QUERIES["full_outer_join"]
    ).fetchall()

    assert len(count) > 2000


def test_unmatched_payments_exist(connection):
    count = connection.execute("""
        SELECT COUNT(*)
        FROM payments p
        LEFT JOIN bookings b
            ON p.booking_id = b.booking_id
        WHERE b.booking_id IS NULL
    """).fetchone()[0]

    assert count > 0


def test_unmatched_customers_exist(connection):
    count = connection.execute("""
        SELECT COUNT(*)
        FROM bookings b
        LEFT JOIN customers c
            ON b.customer_id = c.customer_id
        WHERE c.customer_id IS NULL
    """).fetchone()[0]

    assert count > 0


def test_sqlite_version(connection):
    version = sqlite3.sqlite_version_info

    assert version >= (3, 39, 0)
