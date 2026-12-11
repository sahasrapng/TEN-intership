import numpy as np
import pandas as pd
def generate_sales(count=20000, seed=42,
                   start_date="2023-01-01",
                   end_date="2025-12-31"):
    if not isinstance(count, int) or isinstance(count, bool) or count <= 0:
        raise ValueError("Record count must be a positive integer.")
    start = pd.Timestamp(start_date)
    end = pd.Timestamp(end_date)
    if pd.isna(start) or pd.isna(end) or start > end:
        raise ValueError("Invalid date range.")
    rng = np.random.default_rng(seed)
    date_range = (end - start).days + 1
    transaction_dates = start + pd.to_timedelta(
        rng.integers(0, date_range, count),
        unit="D"
    )
    categories = np.array([
        "Electronics", "Clothing", "Home", "Books", "Beauty"
    ])
    products = {
        "Electronics": ["Laptop", "Headphones", "Smartphone", "Tablet"],
        "Clothing": ["T-Shirt", "Jeans", "Jacket", "Shoes"],
        "Home": ["Lamp", "Chair", "Table", "Cookware"],
        "Books": ["Novel", "Textbook", "Comics", "Biography"],
        "Beauty": ["Skincare", "Perfume", "Shampoo", "Makeup"]
    }
    regions = np.array([
        "North", "South", "East", "West", "Central"
    ])
    category = rng.choice(categories, count)
    region = rng.choice(regions, count)
    product = np.array([
        rng.choice(products[item]) for item in category
    ])
    quantity = rng.integers(1, 10, count)
    base_prices = {
        "Laptop": 55000,
        "Headphones": 2500,
        "Smartphone": 22000,
        "Tablet": 18000,
        "T-Shirt": 700,
        "Jeans": 1500,
        "Jacket": 2500,
        "Shoes": 2200,
        "Lamp": 900,
        "Chair": 3500,
        "Table": 5000,
        "Cookware": 1800,
        "Novel": 350,
        "Textbook": 800,
        "Comics": 250,
        "Biography": 450,
        "Skincare": 650,
        "Perfume": 1200,
        "Shampoo": 350,
        "Makeup": 900
    }
    unit_price = np.array([
        base_prices[item] for item in product
    ], dtype=float)
    unit_price *= rng.uniform(0.85, 1.15, count)
unit_price = unit_price.round(2)
discount = rng.uniform(0, 0.30, count)
revenue = (
    quantity * unit_price * (1 - discount)
).round(2)
    return pd.DataFrame({
        "transaction_id": np.arange(1, count + 1),
        "transaction_date": transaction_dates,
        "product": product,
        "category": category,
        "region": region,
        "quantity": quantity,
        "unit_price": unit_price.round(2),
        "discount": discount.round(3),
        "revenue": revenue.round(2)
    })
