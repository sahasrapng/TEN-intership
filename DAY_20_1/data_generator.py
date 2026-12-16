
from pathlib import Path

import numpy as np
import pandas as pd


# Default settings
DEFAULT_RECORDS = 40000
DEFAULT_SEED = 42
DEFAULT_OUTPUT_FILE = Path("data/raw_sales_data.csv")


def generate_sales_data(n_records=DEFAULT_RECORDS, seed=DEFAULT_SEED):
    """
    Generate synthetic food delivery sales data.
    """

    if not isinstance(n_records, int) or isinstance(n_records, bool):
        raise TypeError("n_records must be an integer.")

    if n_records <= 0:
        raise ValueError("n_records must be greater than zero.")

    rng = np.random.default_rng(seed)

    products = [
        "Biryani", "Pizza", "Burger", "Dosa", "Fried Rice",
        "Noodles", "Sandwich", "Pasta", "Meals", "Wrap"
    ]

    categories = [
        "Indian", "Italian", "Fast Food",
        "Chinese", "South Indian"
    ]

    cities = [
        "Visakhapatnam", "Hyderabad", "Bengaluru",
        "Chennai", "Vijayawada", "Mumbai", "Delhi", "Pune"
    ]

    payment_methods = ["UPI", "Card", "Cash", "Wallet"]

    statuses = [
        "Delivered", "Delivered", "Delivered",
        "Delivered", "Pending", "Cancelled"
    ]

    dates = pd.date_range(
        start="2025-01-01",
        end="2025-12-31",
        freq="D"
    )

    df = pd.DataFrame({
        "order_id": np.arange(1, n_records + 1),

        "order_date": rng.choice(
            dates,
            size=n_records
        ),

        "city": rng.choice(
            cities,
            size=n_records
        ),

        "product": rng.choice(
            products,
            size=n_records
        ),

        "category": rng.choice(
            categories,
            size=n_records
        ),

        "quantity": rng.integers(
            1, 6,
            size=n_records
        ),

        "unit_price": np.round(
            rng.uniform(80, 800, size=n_records),
            2
        ),

        "discount": rng.choice(
            [0.00, 0.05, 0.10, 0.15, 0.20],
            size=n_records
        ),

        "delivery_time": np.round(
            rng.uniform(10, 90, size=n_records),
            2
        ),

        "status": rng.choice(
            statuses,
            size=n_records
        ),

        "payment_method": rng.choice(
            payment_methods,
            size=n_records
        )
    })

    # Calculate total amount with two-decimal rounding.
    df["total_amount"] = (
        df["quantity"] * df["unit_price"]
    ).round(2)

    # Calculate discounted final amount with two-decimal rounding.
    df["final_amount"] = (
        df["total_amount"] * (1 - df["discount"])
    ).round(2)

    # Keep the expected column order.
    df = df[
        [
            "order_id",
            "order_date",
            "city",
            "product",
            "category",
            "quantity",
            "unit_price",
            "discount",
            "total_amount",
            "final_amount",
            "delivery_time",
            "status",
            "payment_method"
        ]
    ]

    return df


def save_sales_data(
    df,
    output_path=DEFAULT_OUTPUT_FILE
):
    """Save sales data to CSV."""

    if not isinstance(df, pd.DataFrame):
        raise TypeError("Input must be a pandas DataFrame.")

    if df.empty:
        raise ValueError("Cannot save an empty dataset.")

    output_path = Path(output_path)

    output_path.parent.mkdir(
        parents=True,
        exist_ok=True
    )

    df.to_csv(output_path, index=False)

    return output_path


def generate_and_save_data(
    n_records=DEFAULT_RECORDS,
    seed=DEFAULT_SEED,
    output_path=DEFAULT_OUTPUT_FILE
):
    """Generate and save the dataset."""

    df = generate_sales_data(
        n_records=n_records,
        seed=seed
    )

    saved_path = save_sales_data(
        df,
        output_path
    )

    print(f"Generated {len(df):,} records.")
    print(f"Saved dataset to: {saved_path}")

    return df


if __name__ == "__main__":
    generate_and_save_data()
