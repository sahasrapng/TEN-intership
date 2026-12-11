import numpy as np
import pandas as pd

def generate_products(count=15000, seed=42):
    if (
        isinstance(count, bool)
        or not isinstance(count, int)
        or count <= 0
    ):
        raise ValueError("Count must be a positive integer")
    rng = np.random.default_rng(seed)
    categories = [
        "Electronics",
        "Clothing",
        "Home",
        "Books",
        "Beauty"
    ]
    data = pd.DataFrame({
        "product_id": range(1, count + 1),
        "category": rng.choice(categories, count),
        "price": np.round(
            rng.lognormal(mean=5, sigma=0.7, size=count), 2
        ),
        "rating": np.round(rng.uniform(1, 5, count), 2),
        "stock": rng.integers(0, 500, count),
        "sales": rng.integers(1, 1000, count)
    })

    return data
