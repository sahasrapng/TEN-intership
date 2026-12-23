from pathlib import Path

import numpy as np
import pandas as pd


CATEGORIES = ["Food", "Shopping", "Transport", "Bills", "Entertainment"]
REGIONS = ["North", "South", "East", "West", "Central"]
PAYMENT_METHODS = ["UPI", "Card", "Cash", "Net Banking"]


def generate_sales_data(
    records: int = 80000,
    random_state: int = 42,
    start_date: str = "2024-01-01",
    end_date: str = "2026-12-31",
) -> pd.DataFrame:
    """Generate reproducible historical sales transactions."""
    if not isinstance(records, int) or records <= 0:
        raise ValueError("records must be a positive integer")

    dates = pd.date_range(start=start_date, end=end_date, freq="D")
    if len(dates) == 0:
        raise ValueError("Invalid date range")

    rng = np.random.default_rng(random_state)

    category = rng.choice(CATEGORIES, records)
    base_amounts = {
        "Food": 450,
        "Shopping": 1800,
        "Transport": 300,
        "Bills": 1200,
        "Entertainment": 900,
    }

    amounts = np.array(
        [base_amounts[item] for item in category],
        dtype=float,
    )
    amounts *= rng.uniform(0.5, 2.5, records)

    data = pd.DataFrame({
        "transaction_id": np.arange(1, records + 1),
        "date": rng.choice(dates, records),
        "category": category,
        "region": rng.choice(REGIONS, records),
        "payment_method": rng.choice(PAYMENT_METHODS, records),
        "amount": np.round(amounts, 2),
    })

    return data.sort_values("date").reset_index(drop=True)


def save_sales_data(data: pd.DataFrame, path: str) -> None:
    """Save validated transaction data to CSV."""
    destination = Path(path)
    destination.parent.mkdir(parents=True, exist_ok=True)
    data.to_csv(destination, index=False)
