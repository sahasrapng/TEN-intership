SELECT
    o.order_id,
    c.customer_name,
    r.restaurant_name,
    o.order_amount,
    o.delivery_status
FROM orders o
INNER JOIN customers c
    ON o.customer_id = c.customer_id
INNER JOIN restaurants r
    ON o.restaurant_id = r.restaurant_id;
