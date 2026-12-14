import sqlite3

from config import DATABASE_FILE, DATA_DIR


def get_connection():
    DATA_DIR.mkdir(parents=True, exist_ok=True)

    connection = sqlite3.connect(DATABASE_FILE)
    connection.execute("PRAGMA foreign_keys = ON")
    connection.execute("PRAGMA journal_mode = WAL")

    return connection


def create_tables(connection):
    cursor = connection.cursor()

    cursor.executescript("""
        CREATE TABLE IF NOT EXISTS customers (
            customer_id INTEGER PRIMARY KEY,
            customer_name TEXT NOT NULL,
            city TEXT NOT NULL
        );

        CREATE TABLE IF NOT EXISTS restaurants (
            restaurant_id INTEGER PRIMARY KEY,
            restaurant_name TEXT NOT NULL,
            cuisine TEXT NOT NULL
        );

        CREATE TABLE IF NOT EXISTS orders (
            order_id INTEGER PRIMARY KEY,
            customer_id INTEGER NOT NULL,
            restaurant_id INTEGER NOT NULL,
            order_amount REAL NOT NULL,
            delivery_status TEXT NOT NULL,
            FOREIGN KEY(customer_id)
                REFERENCES customers(customer_id),
            FOREIGN KEY(restaurant_id)
                REFERENCES restaurants(restaurant_id)
        );

        CREATE TABLE IF NOT EXISTS payments (
            payment_id INTEGER PRIMARY KEY,
            order_id INTEGER UNIQUE NOT NULL,
            payment_method TEXT NOT NULL,
            payment_amount REAL NOT NULL,
            FOREIGN KEY(order_id)
                REFERENCES orders(order_id)
        );

        CREATE INDEX IF NOT EXISTS idx_orders_customer
        ON orders(customer_id);

        CREATE INDEX IF NOT EXISTS idx_orders_restaurant
        ON orders(restaurant_id);

        CREATE INDEX IF NOT EXISTS idx_payments_order
        ON payments(order_id);
    """)

    connection.commit()
