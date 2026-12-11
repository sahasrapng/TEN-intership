import numpy as np
import pandas as pd


def generate_products(count=15000, seed=42):
    if not isinstance(count, int) or isinstance(count, bool) or count <= 0:
        raise ValueError("Record count must be a positive integer.")

    rng = np.random.default_rng(seed)

    categories = np.array([
        "Electronics", "Clothing", "Home", "Books", "Beauty"
    ])

    category = rng.choice(categories, count)
    original_price = rng.lognormal(4.2, 0.55, count)
    discount_ratio = rng.uniform(0, 0.4, count)
    price = original_price * (1 - discount_ratio)

    stock = rng.integers(0, 500, count)
    warehouse_capacity = rng.integers(100, 700, count)
    rating = rng.uniform(2.5, 5.0, count)
    marketing_spend = rng.uniform(0, 1000, count)

    dates = pd.to_datetime(
        rng.integers(
            pd.Timestamp("2024-01-01").value // 10**9,
            pd.Timestamp("2025-01-01").value // 10**9,
            count
        ),
        unit="s"
    )

    month = dates.month
    weekday = dates.dayofweek

    availability = stock / warehouse_capacity
    month_sin = np.sin(2 * np.pi * month / 12)
    month_cos = np.cos(2 * np.pi * month / 12)
    is_weekend = (weekday >= 5).astype(int)

    category_effects = {
        "Electronics": 15,
        "Clothing": 8,
        "Home": 5,
        "Books": -5,
        "Beauty": 12
    }

    category_effect = np.array([
        category_effects[c] for c in category
    ])

    sales_mean = (
        120
        + 110 * discount_ratio
        - 13 * np.log1p(price)
        + 10 * (rating - 3)
        + 35 * availability
        + 9 * month_sin
        + 6 * month_cos
        + 7 * is_weekend
        + 0.03 * marketing_spend
        + category_effect
    )

    noise = rng.normal(0, 8, count)
    sales = np.maximum(0, np.round(sales_mean + noise)).astype(int)

    return pd.DataFrame({
        "product_id": np.arange(1, count + 1),
        "category": category,
        "order_date": dates,
        "original_price": original_price.round(2),
        "price": price.round(2),
        "stock": stock,
        "warehouse_capacity": warehouse_capacity,
        "rating": rating.round(2),
        "marketing_spend": marketing_spend.round(2),
        "sales": sales
    })
