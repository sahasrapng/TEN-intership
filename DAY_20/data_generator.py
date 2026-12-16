import numpy as np
import pandas as pd
from config import N_RECORDS, RANDOM_STATE
def generate_customer_data(n_records=N_RECORDS):
    if not isinstance(n_records, int) or n_records < 10:
        raise ValueError("Records must be an integer of at least 10.")
    rng = np.random.default_rng(RANDOM_STATE)
    groups = rng.choice(
        [0, 1, 2, 3],
        size=n_records,
        p=[0.30, 0.25, 0.25, 0.20]
    )
    orders = np.zeros(n_records)
    order_value = np.zeros(n_records)
    delivery_time = np.zeros(n_records)
    rating = np.zeros(n_records)
    discounts = np.zeros(n_records)
    late_deliveries = np.zeros(n_records)
    last_order = np.zeros(n_records)
    profiles = {
        0: (5, 250, 35, 3.5, 0.20, 0.10, 60),
        1: (35, 450, 30, 4.5, 0.35, 0.05, 10),
        2: (15, 180, 50, 3.0, 0.70, 0.30, 25),
        3: (60, 650, 25, 4.8, 0.10, 0.02, 5)
    }
    for group, profile in profiles.items():
        mask = groups == group
        count = mask.sum()
        order_mean, value_mean, delivery_mean, rating_mean, discount_mean, late_mean, recent_mean = profile
        orders[mask] = np.maximum(
            1, rng.normal(order_mean, max(2, order_mean * 0.2), count)
        )

        order_value[mask] = np.maximum(
            50, rng.normal(value_mean, value_mean * 0.15, count)
        )

        delivery_time[mask] = np.maximum(
            10, rng.normal(delivery_mean, 5, count)
        )

        rating[mask] = np.clip(
            rng.normal(rating_mean, 0.4, count), 1, 5
        )

        discounts[mask] = np.clip(
            rng.normal(discount_mean, 0.08, count), 0, 1
        )

        late_deliveries[mask] = np.clip(
            rng.normal(late_mean, 0.05, count), 0, 1
        )

        last_order[mask] = np.maximum(
            0, rng.normal(recent_mean, 8, count)
        )

    data = pd.DataFrame({
        "customer_id": np.arange(1, n_records + 1),
        "order_count": orders.round().astype(int),
        "average_order_value": order_value.round(2),
        "total_spend": (orders * order_value).round(2),
        "average_delivery_time": delivery_time.round(2),
        "customer_rating": rating.round(2),
        "discount_usage_rate": discounts.round(3),
        "late_delivery_rate": late_deliveries.round(3),
        "days_since_last_order": last_order.round().astype(int)
    })

    return data
