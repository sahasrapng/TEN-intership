
"""Generate and save synthetic food delivery sales data."""

from pathlib import Path

import numpy as np
import pandas as pd


DEFAULT_RECORDS = 40000
DEFAULT_SEED = 42
OUTPUT_FILE = Path(__file__).resolve().parent / "data" / "food_delivery_sales.csv"


def generate_sales_data(
    n_records=DEFAULT_RECORDS,
    seed=DEFAULT_SEED,
):
    """Generate a reproducible food delivery sales dataset."""

    if not isinstance(n_records, int) or isinstance(n_records, bool):
        raise ValueError("Record count must be an integer.")

    if n_records <= 0:
        raise ValueError("Record count must be greater than zero.")

    rng = np.random.default_rng(seed)

    order_dates = pd.date_range(
        start="2025-01-01",
        end="2025-12-31",
        freq="D",
    )

    quantity = rng.integers(1, 6, n_records)
    unit_price = rng.uniform(50, 1500, n_records).round(2)
    discount = rng.uniform(0, 0.30, n_records).round(2)

    total_amount = (quantity * unit_price).round(2)
    final_amount = (total_amount * (1 - discount)).round(2)

    data = pd.DataFrame({
        "order_id": np.arange(1, n_records + 1),
        "order_date": rng.choice(order_dates, n_records),
        "city": rng.choice(
            ["Visakhapatnam", "Hyderabad", "Bengaluru", "Chennai", "Vijayawada"],
            n_records,
        ),
        "product": rng.choice(
            ["Pizza", "Burger", "Biryani", "Dosa", "Pasta", "Sandwich"],
            n_records,
        ),
        "category": rng.choice(
            ["Fast Food", "Indian", "Beverages", "Desserts"],
            n_records,
        ),
        "quantity": quantity,
        "unit_price": unit_price,
        "discount": discount,
        "total_amount": total_amount,
        "final_amount": final_amount,
        "delivery_time": rng.integers(10, 91, n_records),
        "status": rng.choice(
            ["Delivered", "Cancelled", "Pending"],
            n_records,
            p=[0.75, 0.15, 0.10],
        ),
        "payment_method": rng.choice(
            ["Card", "UPI", "Cash", "Wallet"],
            n_records,
        ),
    })

    return data


def save_sales_data(data, output_file=OUTPUT_FILE):
    """Save sales data after checking the output path."""

    if not isinstance(data, pd.DataFrame):
        raise TypeError("Data must be a pandas DataFrame.")

    if data.empty:
        raise ValueError("Cannot save an empty dataset.")

    output_path = Path(output_file)
    output_path.parent.mkdir(parents=True, exist_ok=True)

    data.to_csv(output_path, index=False)

    return output_path


def generate_and_save_data(
    n_records=DEFAULT_RECORDS,
    seed=DEFAULT_SEED,
    output_file=OUTPUT_FILE,
):
    """Generate sales data and save it as a CSV file."""

    data = generate_sales_data(n_records, seed)
    return save_sales_data(data, output_file)


if __name__ == "__main__":
    saved_path = generate_and_save_data()

    print(f"Dataset saved to: {saved_path}")
    print(f"Records generated: {DEFAULT_RECORDS:,}")
