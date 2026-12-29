
import random
import sqlite3
from pathlib import Path


def validate_config(config):
    required = [
        "record_count",
        "random_seed",
        "customer_ratio",
        "event_ratio",
        "payment_percentage",
        "orphan_booking_percentage",
        "orphan_payment_percentage"
    ]

    for key in required:
        if key not in config:
            raise ValueError(f"Missing configuration: {key}")

    count = config["record_count"]

    if type(count) is not int or count <= 0:
        raise ValueError("record_count must be a positive integer")

    for key in [
        "customer_ratio",
        "event_ratio"
    ]:
        if type(config[key]) is not int or config[key] <= 0:
            raise ValueError(f"{key} must be positive")

    for key in [
        "payment_percentage",
        "orphan_booking_percentage",
        "orphan_payment_percentage"
    ]:
        value = config[key]
        if type(value) not in (int, float) or not 0 <= value <= 100:
            raise ValueError(f"Invalid percentage: {key}")


def create_database(config, db_path=None):
    validate_config(config)

    db_path = Path(
        db_path or config["database_file"]
    )
    db_path.parent.mkdir(parents=True, exist_ok=True)

    rng = random.Random(config["random_seed"])

    count = config["record_count"]
    customer_count = max(1, count // config["customer_ratio"])
    event_count = max(1, count // config["event_ratio"])

    connection = sqlite3.connect(str(db_path))

    try:
        cursor = connection.cursor()

        cursor.execute("PRAGMA foreign_keys = OFF")

        cursor.executescript("""
            DROP TABLE IF EXISTS payments;
            DROP TABLE IF EXISTS bookings;
            DROP TABLE IF EXISTS customers;
            DROP TABLE IF EXISTS events;

            CREATE TABLE customers (
                customer_id INTEGER PRIMARY KEY,
                customer_name TEXT NOT NULL,
                email TEXT NOT NULL,
                city TEXT NOT NULL
            );

            CREATE TABLE events (
                event_id INTEGER PRIMARY KEY,
                event_name TEXT NOT NULL,
                event_category TEXT NOT NULL,
                venue TEXT NOT NULL
            );

            CREATE TABLE bookings (
                booking_id INTEGER PRIMARY KEY,
                customer_id INTEGER NOT NULL,
                event_id INTEGER NOT NULL,
                ticket_quantity INTEGER NOT NULL,
                total_amount REAL NOT NULL,
                booking_status TEXT NOT NULL
            );

            CREATE TABLE payments (
                payment_id INTEGER PRIMARY KEY,
                booking_id INTEGER NOT NULL,
                amount REAL NOT NULL,
                payment_status TEXT NOT NULL
            );
        """)

        cities = [
            "Hyderabad", "Chennai", "Bangalore",
            "Mumbai", "Delhi", "Pune"
        ]

        categories = [
            "Concert", "Sports", "Theatre",
            "Comedy", "Festival"
        ]

        customers = [
            (
                i,
                f"Customer_{i}",
                f"customer{i}@example.com",
                rng.choice(cities)
            )
            for i in range(1, customer_count + 1)
        ]

        events = [
            (
                i,
                f"Event_{i}",
                rng.choice(categories),
                f"Venue_{i}"
            )
            for i in range(1, event_count + 1)
        ]

        cursor.executemany(
            "INSERT INTO customers VALUES (?, ?, ?, ?)",
            customers
        )

        cursor.executemany(
            "INSERT INTO events VALUES (?, ?, ?, ?)",
            events
        )

        bookings = []

        for i in range(1, count + 1):
            customer_id = rng.randint(1, customer_count)
            event_id = rng.randint(1, event_count)

            # Deliberately create unmatched customer references
            if rng.random() < config["orphan_booking_percentage"] / 100:
                customer_id = customer_count + rng.randint(1, 1000)

            bookings.append((
                i,
                customer_id,
                event_id,
                rng.randint(1, 6),
                round(rng.uniform(200, 10000), 2),
                rng.choice(["Confirmed", "Pending", "Cancelled"])
            ))

        cursor.executemany(
            "INSERT INTO bookings VALUES (?, ?, ?, ?, ?, ?)",
            bookings
        )

        payments = []
        payment_id = 1

        for booking in bookings:
            if rng.random() < config["payment_percentage"] / 100:
                payments.append((
                    payment_id,
                    booking[0],
                    booking[4],
                    rng.choice(["Paid", "Pending", "Failed"])
                ))
                payment_id += 1

        # Deliberately create unmatched payment records
        orphan_count = int(
            count * config["orphan_payment_percentage"] / 100
        )

        for _ in range(orphan_count):
            payments.append((
                payment_id,
                count + rng.randint(1, 100000),
                round(rng.uniform(200, 10000), 2),
                "Paid"
            ))
            payment_id += 1

        cursor.executemany(
            "INSERT INTO payments VALUES (?, ?, ?, ?)",
            payments
        )

        cursor.executescript("""
            CREATE INDEX idx_bookings_customer
                ON bookings(customer_id);

            CREATE INDEX idx_bookings_event
                ON bookings(event_id);

            CREATE INDEX idx_payments_booking
                ON payments(booking_id);
        """)

        connection.commit()

        return {
            "customers": customer_count,
            "events": event_count,
            "bookings": count,
            "payments": len(payments),
            "database": str(db_path)
        }

    except Exception:
        connection.rollback()
        raise

    finally:
        connection.close()
