
import sqlite3

from src.benchmark import execute_join_benchmarks


def test_benchmark_results():
    connection = sqlite3.connect(":memory:")

    connection.executescript("""
        CREATE TABLE customers (
            customer_id INTEGER PRIMARY KEY,
            customer_name TEXT,
            city TEXT
        );

        CREATE TABLE events (
            event_id INTEGER PRIMARY KEY,
            event_name TEXT,
            event_category TEXT,
            venue TEXT
        );

        CREATE TABLE bookings (
            booking_id INTEGER PRIMARY KEY,
            customer_id INTEGER,
            event_id INTEGER,
            ticket_quantity INTEGER,
            total_amount REAL,
            booking_status TEXT
        );

        CREATE TABLE payments (
            payment_id INTEGER PRIMARY KEY,
            booking_id INTEGER,
            amount REAL,
            payment_status TEXT
        );

        INSERT INTO customers VALUES
            (1, 'Test Customer', 'Hyderabad');

        INSERT INTO events VALUES
            (1, 'Test Event', 'Concert', 'Test Venue');

        INSERT INTO bookings VALUES
            (1, 1, 1, 2, 1000, 'Confirmed'),
            (2, 1, 1, 1, 500, 'Pending');

        INSERT INTO payments VALUES
            (1, 1, 1000, 'Paid'),
            (2, 99, 200, 'Paid');
    """)

    results = execute_join_benchmarks(connection)

    assert len(results) == 4

    for result in results.values():
        assert result["rows_returned"] >= 0
        assert result["execution_time_seconds"] >= 0

    connection.close()


def test_benchmark_empty_tables():
    connection = sqlite3.connect(":memory:")

    connection.executescript("""
        CREATE TABLE customers (
            customer_id INTEGER PRIMARY KEY,
            customer_name TEXT,
            city TEXT
        );

        CREATE TABLE events (
            event_id INTEGER PRIMARY KEY,
            event_name TEXT,
            event_category TEXT,
            venue TEXT
        );

        CREATE TABLE bookings (
            booking_id INTEGER PRIMARY KEY,
            customer_id INTEGER,
            event_id INTEGER,
            ticket_quantity INTEGER,
            total_amount REAL,
            booking_status TEXT
        );

        CREATE TABLE payments (
            payment_id INTEGER PRIMARY KEY,
            booking_id INTEGER,
            amount REAL,
            payment_status TEXT
        );
    """)

    results = execute_join_benchmarks(connection)

    for result in results.values():
        assert result["rows_returned"] == 0

    connection.close()
