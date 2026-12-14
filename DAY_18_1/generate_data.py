import random
import sqlite3
from config import (
    CUSTOMER_COUNT,
    RESTAURANT_COUNT,
    ORDER_COUNT,
    PAYMENT_COUNT,
    RANDOM_SEED,
    BATCH_SIZE
)
from database import create_tables
from itertools import islice
CITIES = [
    "Visakhapatnam",
    "Hyderabad",
    "Bangalore",
    "Chennai",
    "Mumbai",
    "Delhi"
]
CUISINES = [
    "Indian",
    "Chinese",
    "Italian",
    "Mexican",
    "Continental"
]
STATUSES = [
    "Delivered",
    "Preparing",
    "Cancelled",
    "Out for Delivery"
]
PAYMENT_METHODS = [
    "UPI",
    "Card",
    "Cash",
    "Net Banking"
]
def insert_batches(cursor, query, records):
    iterator = iter(records)
    while True:
        batch = list(islice(iterator, BATCH_SIZE))
        if not batch:
            break
        cursor.executemany(query, batch)
def generate_dataset(connection):
    random.seed(RANDOM_SEED)
    create_tables(connection)
    cursor = connection.cursor()
    cursor.executescript("""
        DELETE FROM payments;
        DELETE FROM orders;
        DELETE FROM customers;
        DELETE FROM restaurants;
    """)
    customer_data = [
        (
            i,
            f"Customer_{i}",
            random.choice(CITIES)
        )
        for i in range(1, CUSTOMER_COUNT + 1)
    ]
    restaurant_data = [
        (
            i,
            f"Restaurant_{i}",
            random.choice(CUISINES)
        )
        for i in range(1, RESTAURANT_COUNT + 1)
    ]
    order_data = [
        (
            i,
            random.randint(1, CUSTOMER_COUNT),
            random.randint(1, RESTAURANT_COUNT),
            round(random.uniform(100, 2000), 2),
            random.choice(STATUSES)
        )
        for i in range(1, ORDER_COUNT + 1)
    ]
    payment_data = [
        (
            i,
            i,
            random.choice(PAYMENT_METHODS),
            round(random.uniform(100, 2000), 2)
        )
        for i in range(1, PAYMENT_COUNT + 1)
    ]
    insert_batches(
        cursor,
        "INSERT INTO customers VALUES (?, ?, ?)",
        customer_data
    )
    insert_batches(
        cursor,
        "INSERT INTO restaurants VALUES (?, ?, ?)",
        restaurant_data
    )
    insert_batches(
        cursor,
        """
        INSERT INTO orders
        VALUES (?, ?, ?, ?, ?)
        """,
        order_data
    )
    insert_batches(
        cursor,
        """
        INSERT INTO payments
        VALUES (?, ?, ?, ?)
        """,
        payment_data
    )
    connection.commit()
    print("Database generated successfully.")
    return {
        "customers": CUSTOMER_COUNT,
        "restaurants": RESTAURANT_COUNT,
        "orders": ORDER_COUNT,
        "payments": PAYMENT_COUNT
    }
