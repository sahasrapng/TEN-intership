
import numpy as np
import pandas as pd


PRODUCTS = {
    "Laptop": ("Electronics", 55000),
    "Phone": ("Electronics", 25000),
    "Headphones": ("Electronics", 3000),
    "T-Shirt": ("Clothing", 800),
    "Jeans": ("Clothing", 1800),
    "Shoes": ("Clothing", 2500),
    "Chair": ("Home", 4000),
    "Table": ("Home", 6500),
    "Book": ("Books", 400),
    "Novel": ("Books", 350),
    "Skincare Kit": ("Beauty", 1200),
    "Perfume": ("Beauty", 2200),
}

REGIONS = ["North", "South", "East", "West", "Central"]


def generate_sales(
    count=20000,
    seed=42,
    start_date="2023-01-01",
    end_date="2025-12-31"
):
    if not isinstance(count, int) or isinstance(count, bool) or count <= 0:
        raise ValueError("Record count must be a positive integer.")

    dates = pd.to_datetime([start_date, end_date], errors="coerce")

    if dates.isna().any() or dates[0] > dates[1]:
        raise ValueError("Invalid date range.")

    rng = np.random.default_rng(seed)

    product_names = list(PRODUCTS.keys())
    selected_products = rng.choice(product_names, count)

    product_categories = [
        PRODUCTS[product][0] for product in selected_products
    ]

    base_prices = np.array([
        PRODUCTS[product][1] for product in selected_products
    ], dtype=float)

    transaction_dates = pd.to_datetime(
        rng.integers(
            dates[0].value // 10**9,
            dates[1].value // 10**9 + 1,
            count
        ),
        unit="s"
    )

    quantity = rng.integers(1, 6, count)

    unit_price = base_prices * rng.uniform(0.85, 1.15, count)
    unit_price = np.round(unit_price, 2)

    discount = np.round(rng.uniform(0, 0.30, count), 3)

    revenue = np.round(
        quantity * unit_price * (1 - discount), 2
    )

    return pd.DataFrame({
        "transaction_id": np.arange(1, count + 1),
        "transaction_date": transaction_dates,
        "product": selected_products,
        "category": product_categories,
        "region": rng.choice(REGIONS, count),
        "quantity": quantity,
        "unit_price": unit_price,
        "discount": discount,
        "revenue": revenue
    })
