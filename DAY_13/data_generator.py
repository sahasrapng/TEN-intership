import numpy as np
import pandas as pd
from pathlib import Path
def generate_catalogue(
    record_count=5000,
    output_path="data/products.csv",
    seed=42
):
    if record_count <= 0:
        raise ValueError("Record count must be positive.")

    rng = np.random.default_rng(seed)
     categories = [
        "Electronics",
        "Clothing",
        "Books",
        "Home",
        "Beauty",
        "Sports"
    ]

    data = pd.DataFrame({
        "product_id": range(1, record_count + 1),
        "product_name": [
            f"Product_{i}" for i in range(1, record_count + 1)
        ],
        "category": rng.choice(categories, record_count),
        "price": np.round(
            rng.uniform(100, 50000, record_count), 2
        ),
        "rating": np.round(
            rng.uniform(1, 5, record_count), 1
        ),
        "stock": rng.integers(0, 1000, record_count),
        "units_sold": rng.integers(0, 5000, record_count)
    })

    Path(output_path).parent.mkdir(
        parents=True, exist_ok=True
    )

    data.to_csv(output_path, index=False)

    return data


if __name__ == "__main__":
    generate_catalogue()
