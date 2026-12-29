
import sqlite3

import pytest

from src.sql_database import create_database, validate_config


@pytest.fixture
def config(tmp_path):
    return {
        "record_count": 2000,
        "random_seed": 42,
        "customer_ratio": 5,
        "event_ratio": 100,
        "payment_percentage": 90,
        "orphan_booking_percentage": 1,
        "orphan_payment_percentage": 1,
        "database_file": str(tmp_path / "booking.db")
    }


def test_database_creation(config):
    result = create_database(config)

    assert result["bookings"] == 2000
    assert result["customers"] == 400
    assert result["events"] == 20
    assert result["payments"] > 0


def test_tables_exist(config):
    create_database(config)

    connection = sqlite3.connect(config["database_file"])

    tables = {
        row[0]
        for row in connection.execute(
            "SELECT name FROM sqlite_master WHERE type='table'"
        )
    }

    connection.close()

    assert {
        "customers", "events", "bookings", "payments"
    }.issubset(tables)


def test_indexes_exist(config):
    create_database(config)

    connection = sqlite3.connect(config["database_file"])

    indexes = {
        row[0]
        for row in connection.execute(
            "SELECT name FROM sqlite_master WHERE type='index'"
        )
    }

    connection.close()

    assert "idx_bookings_customer" in indexes
    assert "idx_bookings_event" in indexes
    assert "idx_payments_booking" in indexes


def test_invalid_record_count(config):
    config["record_count"] = -1

    with pytest.raises(ValueError):
        validate_config(config)


def test_invalid_percentage(config):
    config["payment_percentage"] = 150

    with pytest.raises(ValueError):
        validate_config(config)


def test_missing_configuration():
    with pytest.raises(ValueError):
        validate_config({"record_count": 100})
