QUERIES = {
    "inner_join": """
        SELECT COUNT(*)
        FROM orders o
        INNER JOIN customers c
            ON o.customer_id = c.customer_id
        INNER JOIN restaurants r
            ON o.restaurant_id = r.restaurant_id
    """,

    "left_join": """
        SELECT COUNT(*)
        FROM orders o
        LEFT JOIN payments p
            ON o.order_id = p.order_id
    """,

    "right_join": """
        SELECT COUNT(*)
        FROM payments p
        RIGHT JOIN orders o
            ON p.order_id = o.order_id
    """,

    "full_join": """
        SELECT COUNT(*)
        FROM orders o
        FULL OUTER JOIN payments p
            ON o.order_id = p.order_id
    """,

    "multi_table_join": """
        SELECT COUNT(*)
        FROM orders o
        INNER JOIN customers c
            ON o.customer_id = c.customer_id
        INNER JOIN restaurants r
            ON o.restaurant_id = r.restaurant_id
        LEFT JOIN payments p
            ON o.order_id = p.order_id
    """
}
