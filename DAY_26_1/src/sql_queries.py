import sqlite3
import pandas as pd


class QueryError(Exception):
    """Raised when a SQL query fails."""


# 1. INNER JOIN
INNER_JOIN = """
SELECT
    t.transaction_id,
    t.transaction_date,
    t.account_id,
    a.customer_name,
    a.account_type,
    a.city,
    t.transaction_type,
    t.category,
    t.amount
FROM transactions AS t
INNER JOIN accounts AS a
    ON t.account_id = a.account_id
ORDER BY t.transaction_id
"""


# 2. LEFT OUTER JOIN
LEFT_JOIN = """
SELECT
    a.account_id,
    a.customer_name,
    a.account_type,
    t.transaction_id,
    t.transaction_date,
    t.transaction_type,
    t.category,
    t.amount
FROM accounts AS a
LEFT OUTER JOIN transactions AS t
    ON a.account_id = t.account_id
ORDER BY a.account_id
"""


# 3. RIGHT OUTER JOIN
RIGHT_JOIN = """
SELECT
    t.transaction_id,
    t.account_id,
    a.customer_name,
    a.account_type,
    t.transaction_date,
    t.transaction_type,
    t.amount
FROM transactions AS t
RIGHT OUTER JOIN accounts AS a
    ON t.account_id = a.account_id
ORDER BY a.account_id
"""


# 4. FULL OUTER JOIN
FULL_JOIN = """
SELECT
    a.account_id AS account_account_id,
    t.account_id AS transaction_account_id,
    a.customer_name,
    a.account_type,
    t.transaction_id,
    t.transaction_date,
    t.transaction_type,
    t.category,
    t.amount
FROM accounts AS a
FULL OUTER JOIN transactions AS t
    ON a.account_id = t.account_id
ORDER BY COALESCE(a.account_id, t.account_id)
"""


# 5. Account-wise income and expenses
ACCOUNT_SUMMARY = """
SELECT
    a.account_id,
    a.customer_name,
    a.account_type,
    COUNT(t.transaction_id) AS transaction_count,
    COALESCE(
        SUM(CASE
            WHEN t.transaction_type = 'Income' THEN t.amount
            ELSE 0
        END),
        0
    ) AS total_income,
    COALESCE(
        SUM(CASE
            WHEN t.transaction_type = 'Expense' THEN t.amount
            ELSE 0
        END),
        0
    ) AS total_expense
FROM accounts AS a
LEFT JOIN transactions AS t
    ON a.account_id = t.account_id
GROUP BY
    a.account_id,
    a.customer_name,
    a.account_type
ORDER BY a.account_id
"""


# 6. Category-wise expense analysis
CATEGORY_SUMMARY = """
SELECT
    category,
    COUNT(*) AS transaction_count,
    SUM(amount) AS total_amount,
    AVG(amount) AS average_amount
FROM transactions
WHERE transaction_type = ?
GROUP BY category
ORDER BY total_amount DESC
"""


def execute_query(connection, query, parameters=None):
    if not isinstance(query, str) or not query.strip():
        raise ValueError("SQL query cannot be empty")

    try:
        return pd.read_sql_query(
            query,
            connection,
            params=parameters or ()
        )

    except (sqlite3.Error, pd.errors.DatabaseError) as exc:
        raise QueryError(f"SQL execution failed: {exc}") from exc


def run_all_joins(connection):
    return {
        "inner_join": execute_query(connection, INNER_JOIN),
        "left_join": execute_query(connection, LEFT_JOIN),
        "right_join": execute_query(connection, RIGHT_JOIN),
        "full_join": execute_query(connection, FULL_JOIN),
        "account_summary": execute_query(connection, ACCOUNT_SUMMARY),
        "category_summary": execute_query(
            connection,
            CATEGORY_SUMMARY,
            ("Expense",)
        )
    }


def explain_query_plan(connection, query):
    """Return SQLite's query plan for performance inspection."""

    if not isinstance(query, str) or not query.strip():
        raise ValueError("SQL query cannot be empty")

    try:
        return execute_query(
            connection,
            "EXPLAIN QUERY PLAN " + query
        )

    except QueryError:
        raise
