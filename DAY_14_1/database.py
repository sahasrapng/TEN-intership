import sqlite3
import time

def create_database(connection):
    cursor = connection.cursor()

    cursor.executescript("""
        DROP TABLE IF EXISTS inventory;
        DROP TABLE IF EXISTS products;
        DROP TABLE IF EXISTS categories;

        CREATE TABLE categories (
            category_id INTEGER PRIMARY KEY,
            category_name TEXT NOT NULL
        );

        CREATE TABLE products (
            product_id INTEGER PRIMARY KEY,
            product_name TEXT NOT NULL,
            category_id INTEGER,
            price REAL NOT NULL
        );

        CREATE TABLE inventory (
            inventory_id INTEGER PRIMARY KEY,
            product_id INTEGER NOT NULL,
            stock INTEGER NOT NULL
        );

        CREATE INDEX idx_products_category
        ON products(category_id);

        CREATE INDEX idx_inventory_product
        ON inventory(product_id);
    """)

    connection.commit()


def populate_database(connection, record_count, batch_size, seed=42):
    if record_count <= 0 or batch_size <= 0:
        raise ValueError("Record count and batch size must be positive.")

    cursor = connection.cursor()

    categories = [
        (i, f"Category_{i}")
        for i in range(1, 101)
    ]

    cursor.executemany(
        "INSERT INTO categories VALUES (?, ?)",
        categories
    )

    products = []
    inventory = []

    for product_id in range(1, record_count + 1):
        category_id = ((product_id - 1) % 100) + 1

        # Some products deliberately have no category.
        if product_id % 1000 == 0:
            category_id = None

        products.append((
            product_id,
            f"Product_{product_id}",
            category_id,
            round(100 + (product_id % 50000) * 1.25, 2)
        ))

        # Some products deliberately have no inventory.
        if product_id % 10 != 0:
            inventory.append((
                product_id,
                product_id,
                product_id % 500
            ))

        if len(products) >= batch_size:
            cursor.executemany(
                "INSERT INTO products VALUES (?, ?, ?, ?)",
                products
            )
            products.clear()

        if len(inventory) >= batch_size:
            cursor.executemany(
                "INSERT INTO inventory VALUES (?, ?, ?)",
                inventory
            )
            inventory.clear()

    if products:
        cursor.executemany(
            "INSERT INTO products VALUES (?, ?, ?, ?)",
            products
        )

    if inventory:
        cursor.executemany(
            "INSERT INTO inventory VALUES (?, ?, ?)",
            inventory
        )

    # Add inventory records without matching products.
    orphan_inventory = [
        (record_count + i, record_count + i, 25)
        for i in range(1, 101)
    ]

    cursor.executemany(
        "INSERT INTO inventory VALUES (?, ?, ?)",
        orphan_inventory
    )

    connection.commit()


JOIN_QUERIES = {
    "inner_join": """
        SELECT p.product_id, p.product_name,
               c.category_name, p.price
        FROM products p
        INNER JOIN categories c
            ON p.category_id = c.category_id
    """,

    "left_outer_join": """
        SELECT p.product_id, p.product_name,
               i.stock
        FROM products p
        LEFT OUTER JOIN inventory i
            ON p.product_id = i.product_id
    """,

    "right_outer_join": """
        SELECT p.product_id, p.product_name,
               i.product_id AS inventory_product_id,
               i.stock
        FROM products p
        RIGHT OUTER JOIN inventory i
            ON p.product_id = i.product_id
    """,

    "full_outer_join": """
        SELECT p.product_id, p.product_name,
               i.product_id AS inventory_product_id,
               i.stock
        FROM products p
        FULL OUTER JOIN inventory i
            ON p.product_id = i.product_id
    """
}


def execute_join_queries(connection):
    results = {}

    for name, query in JOIN_QUERIES.items():
        start = time.perf_counter()

        cursor = connection.execute(query)

        row_count = 0

        while True:
            rows = cursor.fetchmany(1000)

            if not rows:
                break

            row_count += len(rows)

        elapsed = time.perf_counter() - start

        results[name] = {
            "rows_returned": row_count,
            "execution_time_seconds": round(elapsed, 6)
        }

    return results


def get_table_counts(connection):
    counts = {}

    for table in ["products", "categories", "inventory"]:
        counts[table] = connection.execute(
            f"SELECT COUNT(*) FROM {table}"
        ).fetchone()[0]

    return counts
