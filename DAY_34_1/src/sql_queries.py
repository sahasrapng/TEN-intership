
JOIN_QUERIES = {
    "inner_join": """
        SELECT
            b.booking_id,
            c.customer_name,
            c.city,
            e.event_name,
            e.event_category,
            b.ticket_quantity,
            b.total_amount
        FROM bookings AS b
        INNER JOIN customers AS c
            ON b.customer_id = c.customer_id
        INNER JOIN events AS e
            ON b.event_id = e.event_id
        WHERE b.booking_status = 'Confirmed'
    """,

    "left_outer_join": """
        SELECT
            b.booking_id,
            b.total_amount,
            p.payment_id,
            p.payment_status
        FROM bookings AS b
        LEFT OUTER JOIN payments AS p
            ON b.booking_id = p.booking_id
    """,

    "right_outer_join": """
        SELECT
            b.booking_id,
            p.payment_id,
            p.amount,
            p.payment_status
        FROM payments AS p
        RIGHT OUTER JOIN bookings AS b
            ON p.booking_id = b.booking_id
    """,

    "full_outer_join": """
        SELECT
            b.booking_id,
            p.payment_id,
            b.total_amount,
            p.amount,
            p.payment_status
        FROM bookings AS b
        FULL OUTER JOIN payments AS p
            ON b.booking_id = p.booking_id
    """
}
