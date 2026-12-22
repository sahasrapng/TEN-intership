
"""Generate synthetic personal finance data."""

import numpy as np
import pandas as pd

CATEGORIES = [
    "Food",
    "Transport",
    "Shopping",
    "Entertainment",
    "Healthcare"
]


def generate_finance_data(records=75000, seed=42):

    if not isinstance(records, int) or isinstance(records, bool) or records < 1:
        raise ValueError("Records must be a positive integer")

    if records > 1000000:
        raise ValueError("Maximum record limit is 1,000,000")

    rng = np.random.default_rng(seed)

    income = np.clip(
        rng.normal(45000, 12000, records),
        12000,
        150000
    ).round(2)

    category = rng.choice(
        CATEGORIES,
        size=records,
        p=[0.30, 0.18, 0.22, 0.17, 0.13]
    )

    base = {
        "Food": 4500,
        "Transport": 2500,
        "Shopping": 5500,
        "Entertainment": 3000,
        "Healthcare": 2200
    }

    multipliers = rng.lognormal(
        mean=0.0,
        sigma=0.48,
        size=records
    )

    expenses = np.array(
        [base[c] for c in category]
    ) * multipliers

    expenses += income * rng.uniform(
        0.015, 0.10, records
    )

    expenses = np.clip(
        expenses, 100, None
    ).round(2)

    savings = np.maximum(
        income - expenses, 0
    ).round(2)

    dates = (
        pd.to_datetime("2024-01-01")
        + pd.to_timedelta(
            rng.integers(0, 1095, records),
            unit="D"
        )
    )

    return pd.DataFrame({
        "transaction_id": np.arange(1, records + 1),
        "date": dates,
        "income": income,
        "category": category,
        "expenses": expenses,
        "savings": savings,
        "month": dates.month
    })
