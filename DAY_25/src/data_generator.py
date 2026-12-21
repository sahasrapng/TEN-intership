
"""Synthetic transaction data generator."""

import numpy as np
import pandas as pd

CATEGORIES = [
    "Food", "Transport", "Housing", "Utilities",
    "Shopping", "Healthcare", "Entertainment",
    "Education", "Salary", "Freelance"
]

PAYMENT_METHODS = [
    "UPI", "Card", "Cash", "Net Banking", "Wallet"
]


def generate_transactions(n_records=65000, seed=42):

    if (
        not isinstance(n_records, int)
        or isinstance(n_records, bool)
        or n_records < 1
    ):
        raise ValueError("n_records must be a positive integer.")

    rng = np.random.default_rng(seed)

    start = np.datetime64("2024-01-01")

    day_offsets = rng.integers(
        0, 730, size=n_records
    )

    dates = start + day_offsets.astype("timedelta64[D]")

    is_income = rng.random(n_records) < 0.16

    categories = np.empty(n_records, dtype=object)

    categories[~is_income] = rng.choice(
        CATEGORIES[:8],
        size=(~is_income).sum()
    )

    categories[is_income] = rng.choice(
        CATEGORIES[8:],
        size=is_income.sum()
    )

    amounts = np.empty(n_records, dtype=float)

    amounts[~is_income] = np.clip(
        rng.lognormal(
            mean=6.1,
            sigma=0.85,
            size=(~is_income).sum()
        ),
        30,
        80000
    )

    amounts[is_income] = np.clip(
        rng.lognormal(
            mean=9.2,
            sigma=0.55,
            size=is_income.sum()
        ),
        5000,
        250000
    )

    # Introduce a small number of unusual transactions.
    if n_records >= 100:

        indices = rng.choice(
            n_records,
            size=max(1, n_records // 500),
            replace=False
        )

        amounts[indices] *= rng.uniform(
            3.0,
            8.0,
            size=len(indices)
        )

    descriptions = [
        f"{category} transaction"
        for category in categories
    ]

    data = pd.DataFrame({

        "transaction_id": [
            f"TXN{i:07d}"
            for i in range(1, n_records + 1)
        ],

        "date": pd.to_datetime(dates),

        "transaction_type": np.where(
            is_income,
            "income",
            "expense"
        ),

        "category": categories,

        "description": descriptions,

        "amount": np.round(amounts, 2),

        "payment_method": rng.choice(
            PAYMENT_METHODS,
            size=n_records
        )

    })

    return data
