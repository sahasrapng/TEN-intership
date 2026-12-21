import json
import sqlite3
from pathlib import Path

import pandas as pd
import plotly.express as px
import streamlit as st

from src.data_generator import (
    generate_accounts,
    generate_transactions,
    generate_unmatched_transactions
)
from src.database import (
    connect_database,
    create_tables,
    insert_dataframe
)
from src.sql_queries import run_all_joins


BASE_DIR = Path(__file__).resolve().parent

with (BASE_DIR / "config.json").open(
    "r", encoding="utf-8"
) as file:
    CONFIG = json.load(file)


st.set_page_config(
    page_title="Personal Finance Tracker",
    page_icon="💰",
    layout="wide"
)

st.title("Personal Finance Tracker")
st.caption("Level 26 | Structured SQL Joins and Performance Analysis")


@st.cache_resource
def get_database():
    database_path = BASE_DIR / CONFIG["database_file"]
    connection = connect_database(database_path)
    create_tables(connection)

    account_count = connection.execute(
        "SELECT COUNT(*) FROM accounts"
    ).fetchone()[0]

    transaction_count = connection.execute(
        "SELECT COUNT(*) FROM transactions"
    ).fetchone()[0]

    if account_count == 0 and transaction_count == 0:
        accounts = generate_accounts(
            CONFIG["account_count"],
            CONFIG["random_seed"]
        )

        transactions = generate_transactions(
            CONFIG["records"],
            CONFIG["account_count"],
            CONFIG["random_seed"]
        )

        insert_dataframe(connection, accounts, "accounts")
        insert_dataframe(connection, transactions, "transactions")

        unmatched = generate_unmatched_transactions()
        insert_dataframe(connection, unmatched, "transactions")

    return connection


connection = get_database()

account_count = connection.execute(
    "SELECT COUNT(*) FROM accounts"
).fetchone()[0]

transaction_count = connection.execute(
    "SELECT COUNT(*) FROM transactions"
).fetchone()[0]

col1, col2 = st.columns(2)

col1.metric("Accounts", f"{account_count:,}")
col2.metric("Transactions", f"{transaction_count:,}")


st.subheader("SQL Join Operations")

join_options = {
    "INNER JOIN": "inner_join",
    "LEFT OUTER JOIN": "left_join",
    "RIGHT OUTER JOIN": "right_join",
    "FULL OUTER JOIN": "full_join",
    "Account Summary": "account_summary",
    "Category Summary": "category_summary"
}

selected = st.selectbox(
    "Select a SQL operation",
    list(join_options.keys())
)

if st.button("Execute SQL Query", type="primary"):

    try:
        results = run_all_joins(connection)
        result = results[join_options[selected]]

        st.success(f"{selected} executed successfully.")

        st.metric("Returned Rows", f"{len(result):,}")

        st.dataframe(
            result.head(500),
            use_container_width=True
        )

        if selected == "Account Summary":
            chart = px.bar(
                result.head(30),
                x="account_id",
                y=["total_income", "total_expense"],
                barmode="group",
                title="Account-wise Income and Expenses"
            )
            st.plotly_chart(chart, use_container_width=True)

        elif selected == "Category Summary":
            chart = px.pie(
                result,
                names="category",
                values="total_amount",
                title="Expense Distribution by Category"
            )
            st.plotly_chart(chart, use_container_width=True)

        st.download_button(
            "Download Query Results",
            data=result.to_csv(index=False).encode("utf-8"),
            file_name="sql_query_results.csv",
            mime="text/csv"
        )

    except (ValueError, RuntimeError, sqlite3.Error) as exc:
        st.error(f"Query failed: {exc}")


st.subheader("Database Information")

st.write(f"SQLite version: {sqlite3.sqlite_version}")

if st.button("Show Database Query Plan"):
    try:
        plan = pd.read_sql_query(
            """
            EXPLAIN QUERY PLAN
            SELECT t.transaction_id, a.customer_name
            FROM transactions AS t
            INNER JOIN accounts AS a
            ON t.account_id = a.account_id
            """,
            connection
        )

        st.dataframe(plan, use_container_width=True)

    except sqlite3.Error as exc:
        st.error(str(exc))
