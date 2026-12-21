import sqlite3
from pathlib import Path

import pandas as pd


class DatabaseError(Exception):
    """Raised for database setup or query failures."""


def connect_database(database_path):
    path = Path(database_path)
    path.parent.mkdir(parents=True, exist_ok=True)

    connection = sqlite3.connect(str(path))
    connection.execute("PRAGMA foreign_keys = ON")
    connection.execute("PRAGMA journal_mode = WAL")

    return connection


def create_tables(connection):
    try:
        connection.executescript("""
            CREATE TABLE IF NOT EXISTS accounts (
                account_id TEXT PRIMARY KEY,
                customer_name TEXT NOT NULL,
                account_type TEXT NOT NULL,
                city TEXT NOT NULL
            );

            CREATE TABLE IF NOT EXISTS transactions (
                transaction_id INTEGER PRIMARY KEY,
                account_id TEXT NOT NULL,
                transaction_date TEXT NOT NULL,
                transaction_type TEXT NOT NULL,
                category TEXT NOT NULL,
                amount REAL NOT NULL CHECK(amount >= 0)
            );

            CREATE INDEX IF NOT EXISTS idx_transactions_account
            ON transactions(account_id);

            CREATE INDEX IF NOT EXISTS idx_transactions_date
            ON transactions(transaction_date);

            CREATE INDEX IF NOT EXISTS idx_transactions_type
            ON transactions(transaction_type);
        """)
        connection.commit()

    except sqlite3.Error as exc:
        raise DatabaseError(f"Could not create database tables: {exc}") from exc


def insert_dataframe(connection, dataframe, table_name, batch_size=5000):
    allowed_tables = {"accounts", "transactions"}

    if table_name not in allowed_tables:
        raise ValueError("Invalid table name")

    if not isinstance(dataframe, pd.DataFrame):
        raise ValueError("Input must be a pandas DataFrame")

    if dataframe.empty:
        raise ValueError("Cannot insert an empty dataset")

    if not isinstance(batch_size, int) or isinstance(batch_size, bool) or batch_size < 1:
        raise ValueError("batch_size must be a positive integer")

    expected = {
        "accounts": [
            "account_id",
            "customer_name",
            "account_type",
            "city"
        ],
        "transactions": [
            "transaction_id",
            "account_id",
            "transaction_date",
            "transaction_type",
            "category",
            "amount"
        ]
    }

    if list(dataframe.columns) != expected[table_name]:
        raise ValueError(f"Unexpected columns for {table_name}")

    placeholders = ", ".join(["?"] * len(expected[table_name]))
    columns = ", ".join(expected[table_name])

    sql = (
        f"INSERT INTO {table_name} ({columns}) "
        f"VALUES ({placeholders})"
    )

    try:
        cursor = connection.cursor()

        for start in range(0, len(dataframe), batch_size):
            batch = dataframe.iloc[start:start + batch_size]

            cursor.executemany(
                sql,
                batch.itertuples(index=False, name=None)
            )

        connection.commit()

    except sqlite3.Error as exc:
        connection.rollback()
        raise DatabaseError(f"Could not insert {table_name}: {exc}") from exc
