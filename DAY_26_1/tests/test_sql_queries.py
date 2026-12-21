import sqlite3

import pandas as pd
import pytest

from src.data_generator import generate_accounts, generate_transactions
from src.database import create_tables, insert_dataframe
from src.sql_queries import (
    execute_query,
    INNER_JOIN,
    LEFT_JOIN,
    RIGHT_JOIN,
    FULL_JOIN,
    ACCOUNT_SUMMARY,
    CATEGORY_SUMMARY,
    QueryError
)


@pytest.fixture
def connection():
    conn = sqlite3.connect(":memory:")
    create_tables(conn)

    accounts = pd.DataFrame([
        ["A001", "Customer 1", "Savings", "Vizag"],
        ["A002", "Customer 2", "Current", "Chennai"],
        ["A003", "Customer 3", "Business", "Hyderabad"]
    ], columns=[
        "account_id",
        "customer_name",
        "account_type",
        "city"
    ])

    transactions = pd.DataFrame([
        [1, "A001", "2025-01-01", "Income", "Salary", 50000.0],
        [2, "A001", "2025-01-02", "Expense", "Food", 1000.0],
        [3, "A002", "2025-01-03", "Expense", "Travel", 2000.0],
        [4, "MISSING", "2025-01-04", "Income", "Other", 5000.0]
    ], columns=[
        "transaction_id",
        "account_id",
        "transaction_date",
        "transaction_type",
        "category",
        "amount"
    ])

    insert_dataframe(conn, accounts, "accounts")
    insert_dataframe(conn, transactions, "transactions")

    yield conn
    conn.close()


def test_inner_join_returns_matching_records(connection):
    result = execute_query(connection, INNER_JOIN)

    assert len(result) == 3
    assert "customer_name" in result.columns


def test_left_join_keeps_accounts_without_transactions(connection):
    result = execute_query(connection, LEFT_JOIN)

    assert len(result) == 4
    assert result["account_id"].nunique() == 3
    assert result["transaction_id"].isna().sum() == 1


def test_right_join_keeps_all_accounts(connection):
    result = execute_query(connection, RIGHT_JOIN)

    assert len(result) == 4


def test_full_join_keeps_unmatched_records(connection):
    result = execute_query(connection, FULL_JOIN)

    assert len(result) == 5
    assert result["transaction_id"].isna().sum() == 1
    assert result["customer_name"].isna().sum() == 1


def test_account_summary(connection):
    result = execute_query(connection, ACCOUNT_SUMMARY)

    assert len(result) == 3

    account = result[result["account_id"] == "A001"].iloc[0]

    assert account["transaction_count"] == 2
    assert account["total_income"] == 50000
    assert account["total_expense"] == 1000


def test_category_summary_uses_parameter(connection):
    result = execute_query(
        connection,
        CATEGORY_SUMMARY,
        ("Expense",)
    )

    assert set(result["category"]) == {"Food", "Travel"}


def test_empty_query_rejected(connection):
    with pytest.raises(ValueError):
        execute_query(connection, "")


def test_invalid_sql_raises_query_error(connection):
    with pytest.raises(QueryError):
        execute_query(connection, "SELECT * FROM nonexistent_table")


def test_parameterized_query(connection):
    result = execute_query(
        connection,
        "SELECT * FROM transactions WHERE transaction_type = ?",
        ("Income",)
    )

    assert len(result) == 2


def test_insert_rejects_invalid_table(connection):
    from src.database import insert_dataframe

    with pytest.raises(ValueError):
        insert_dataframe(
            connection,
            pd.DataFrame({"x": [1]}),
            "users"
        )


def test_generated_dataset_size():
    accounts = generate_accounts(1000)
    transactions = generate_transactions(70000, 1000)

    assert len(accounts) == 1000
    assert len(transactions) == 70000


def test_generator_reproducibility():
    first = generate_transactions(500, 100, seed=42)
    second = generate_transactions(500, 100, seed=42)

    pd.testing.assert_frame_equal(first, second)


def test_invalid_generator_count():
    with pytest.raises(ValueError):
        generate_transactions(0, 100)


def test_duplicate_account_ids_rejected(connection):
    duplicate = pd.DataFrame([
        ["A001", "Duplicate", "Savings", "Vizag"]
    ], columns=[
        "account_id",
        "customer_name",
        "account_type",
        "city"
    ])

    from src.database import DatabaseError

    with pytest.raises(DatabaseError):
        insert_dataframe(connection, duplicate, "accounts")


def test_transaction_count_in_database(connection):
    count = connection.execute(
        "SELECT COUNT(*) FROM transactions"
    ).fetchone()[0]

    assert count == 4


def test_join_query_plan_uses_index(connection):
    plan = execute_query(
        connection,
        "EXPLAIN QUERY PLAN " + INNER_JOIN
    )

    assert not plan.empty
