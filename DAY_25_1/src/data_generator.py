
"""Generate synthetic personal finance transactions."""

import numpy as np
import pandas as pd


CATEGORIES = [
    "Food",
    "Transport",
    "Shopping",
    "Entertainment",
    "Healthcare",
    "Education",
    "Bills",
    "Rent",
    "Salary",
    "Freelance",
    "Investment",
]

PAYMENT_METHODS = [
    "UPI",
    "Cash",
    "Credit Card",
    "Debit Card",
    "Net Banking",
]


def generate_transactions(records=65000, seed=42):
    """Generate a reproducible transaction dataset."""

    if not isinstance(records, int) or isinstance(records, bool):
        raise ValueError("records must be an integer.")

    if records < 1:
        raise ValueError("records must be greater than zero.")

    rng = np.random.default_rng(seed)

    transaction_types = rng.choice(
        ["Income", "Expense"],
        size=records,
        p=[0.25, 0.75],
    )

    categories = []

    for transaction_type in transaction_types:
        if transaction_type == "Income":
            categories.append(
                rng.choice(["Salary", "Freelance", "Investment"])
            )
        else:
            categories.append(
                rng.choice(CATEGORIES[:8])
            )

    amounts = rng.lognormal(
        mean=6.0,
        sigma=0.8,
        size=records,
    )

    # Introduce a small number of unusual high-value expenses.
    anomaly_count = max(1, int(records * 0.01))
    anomaly_indices = rng.choice(
        records,
        size=anomaly_count,
        replace=False,
    )

    amounts[anomaly_indices] *= 8

    dates = pd.to_datetime("2024-01-01") + pd.to_timedelta(
        rng.integers(0, 1095, size=records),
        unit="D",
    )

    return pd.DataFrame({
        "transaction_id": np.arange(1, records + 1),
        "date": dates,
        "type": transaction_types,
        "category": categories,
        "amount": np.round(amounts, 2),
        "payment_method": rng.choice(
            PAYMENT_METHODS,
            size=records,
        ),
        "description": [
            f"{category} transaction"
            for category in categories
        ],
    })
