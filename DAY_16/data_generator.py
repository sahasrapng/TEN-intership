import numpy as np
import pandas as pd
def generate_customers(count=20000, seed=42):
    if not isinstance(count, int) or isinstance(count, bool) or count < 10:
        raise ValueError("Record count must be an integer of at least 10.")
    rng = np.random.default_rng(seed)
    segments = rng.choice(
        [0, 1, 2, 3],
        size=count,
        p=[0.30, 0.25, 0.25, 0.20]
    )
    profiles = {
        0: (3, 500, 1500, 0.10, 0.04, 4.0),
        1: (15, 1500, 9000, 0.25, 0.08, 4.4),
        2: (7, 300, 2200, 0.65, 0.12, 3.8),
        3: (25, 2500, 18000, 0.15, 0.03, 4.8)
    }
    frequency = np.zeros(count)
    order_value = np.zeros(count)
    recency = np.zeros(count)
    discount_usage = np.zeros(count)
    returns_rate = np.zeros(count)
    rating = np.zeros(count)
    for segment, profile in profiles.items():
        mask = segments == segment
        size = mask.sum()
        freq, value, spend, discount, returns, score = profile
        frequency[mask] = np.maximum(
            1, rng.normal(freq, max(1, freq * 0.20), size)
        )
        order_value[mask] = np.maximum(
            50, rng.normal(value, value * 0.20, size)
        )
        recency[mask] = np.clip(
            rng.normal(
                180 / (freq + 1),
                8,
                size
            ),
            0,
            365
        )

        discount_usage[mask] = np.clip(
            rng.normal(discount, 0.07, size),
            0,
            1
        )

        returns_rate[mask] = np.clip(
            rng.normal(returns, 0.03, size),
            0,
            1
        )

        rating[mask] = np.clip(
            rng.normal(score, 0.35, size),
            1,
            5
        )

    total_spend = frequency * order_value

    categories = rng.choice(
        ["Electronics", "Clothing", "Home", "Books", "Beauty"],
        size=count
    )

    return pd.DataFrame({
        "customer_id": np.arange(1, count + 1),
        "category": categories,
        "purchase_frequency": frequency.round(2),
        "average_order_value": order_value.round(2),
        "total_spend": total_spend.round(2),
        "days_since_last_purchase": recency.round(2),
        "discount_usage_rate": discount_usage.round(3),
        "returns_rate": returns_rate.round(3),
        "average_rating": rating.round(2)
    })
