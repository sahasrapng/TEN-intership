import pytest
from database import create_tables
from queries import execute_queries, explain_query, QUERIES
@pytest.fixture
def database():
    import sqlite3
    connection = sqlite3.connect(":memory:")
    connection.execute("PRAGMA foreign_keys = ON")
    create_tables(connection)
    connection.executemany(
        "INSERT INTO customers VALUES (?, ?, ?)",
        [
            (1, "Customer A", "Vizag"),
            (2, "Customer B", "Hyderabad")
        ]
    )
    connection.executemany(
        "INSERT INTO restaurants VALUES (?, ?, ?)",
        [
            (1, "Restaurant A", "Indian"),
            (2, "Restaurant B", "Chinese")
        ]
    )
    connection.executemany(
        "INSERT INTO orders VALUES (?, ?, ?, ?, ?)",
        [
            (1, 1, 1, 500, "Delivered"),
            (2, 2, 2, 700, "Preparing"),
            (3, 1, 2, 300, "Delivered")
        ]
    )
    connection.executemany(
        "INSERT INTO payments VALUES (?, ?, ?, ?)",
        [
            (1, 1, "UPI", 500),
            (2, 2, "Card", 700)
        ]
    )
    connection.commit()
    yield connection
    connection.close()
def test_inner_join(database):
    result = database.execute("""
        SELECT COUNT(*)
        FROM orders o
        INNER JOIN customers c
        ON o.customer_id = c.customer_id
    """).fetchone()[0]
    assert result == 3
def test_left_join(database):
    result = database.execute("""
        SELECT COUNT(*)
        FROM orders o
        LEFT JOIN payments p
        ON o.order_id = p.order_id
    """).fetchone()[0]
    assert result == 3
def test_right_join(database):
    result = database.execute("""
        SELECT COUNT(*)
        FROM payments p
        RIGHT JOIN orders o
        ON p.order_id = o.order_id
    """).fetchone()[0]
    assert result == 3
def test_full_outer_join(database):
    result = database.execute("""
        SELECT COUNT(*)
        FROM orders o
        FULL OUTER JOIN payments p
        ON o.order_id = p.order_id
    """).fetchone()[0]
    assert result == 3
def test_unpaid_orders(database):
    result = database.execute("""
        SELECT COUNT(*)
        FROM orders o
        LEFT JOIN payments p
        ON o.order_id = p.order_id
        WHERE p.payment_id IS NULL
    """).fetchone()[0]
    assert result == 1
def test_multi_table_join(database):
    result = database.execute("""
        SELECT COUNT(*)
        FROM orders o
        INNER JOIN customers c
        ON o.customer_id = c.customer_id
        INNER JOIN restaurants r
        ON o.restaurant_id = r.restaurant_id
        LEFT JOIN payments p
        ON o.order_id = p.order_id
    """).fetchone()[0]
    assert result == 3
def test_query_execution(database):
    results = execute_queries(database)
    assert len(results) == len(QUERIES)
    for result in results.values():
        assert result["records"] >= 0
        assert result["execution_time"] >= 0
def test_query_plan(database):
    plan = explain_query(database,QUERIES["inner_join"]
    )
    assert len(plan) > 0
def test_empty_tables(database):
    database.execute("DELETE FROM payments")
    database.execute("DELETE FROM orders")
    result = execute_queries(database)
    assert result["inner_join"]["records"] == 0
   assert result["left_join"]["records"] == 0
  
def test_parameterized_query(database):
    result = database.execute(
        "SELECT COUNT(*) FROM orders WHERE order_amount > ?",
        (400,)
    ).fetchone()[0]
    assert result == 2
def test_duplicate_payment_rejected(database):
    import sqlite3
    with pytest.raises(sqlite3.IntegrityError):
        database.execute("""
            INSERT INTO payments
            VALUES (3, 1, 'UPI', 500)
        """)
def test_invalid_foreign_key_rejected(database):
    import sqlite3
    with pytest.raises(sqlite3.IntegrityError):
        database.execute("""
            INSERT INTO orders
            VALUES (4, 999, 1, 500, 'Delivered')
        """)
