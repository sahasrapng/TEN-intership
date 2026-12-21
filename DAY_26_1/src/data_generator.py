import numpy as np
import pandas as pd


def generate_accounts(count=10000, seed=42):
    if not isinstance(count, int) or isinstance(count, bool) or count < 1:
        raise ValueError("Account count must be a positive integer")

    rng = np.random.default_rng(seed)

    return pd.DataFrame({
        "account_id": [f"ACC{i:07d}" for i in range(count)],
        "customer_name": [f"Customer {i}" for i in range(count)],
        "account_type": rng.choice(
            ["Savings", "Current", "Business"],
            size=count
        ),
        "city": rng.choice(
            ["Vizag", "Hyderabad", "Chennai", "Bengaluru"],
            size=count
        )
    })


def generate_transactions(records=70000, account_count=10000, seed=42):
    if not isinstance(records, int) or isinstance(records, bool) or records < 1:
        raise ValueError("Records must be a positive integer")

    if not isinstance(account_count, int) or isinstance(account_count, bool) or account_count < 1:
        raise ValueError("Account count must be a positive integer")

    rng = np.random.default_rng(seed)

    account_numbers = rng.integers(
        0,
        account_count,
        size=records
    )

    transaction_types = rng.choice(
        ["Income", "Expense"],
        size=records,
        p=[0.25, 0.75]
    )

    amounts = np.round(
        rng.uniform(50, 25000, size=records),
        2
    )

    return pd.DataFrame({
        "transaction_id": np.arange(1, records + 1),
        "account_id": [
            f"ACC{number:07d}" for number in account_numbers
        ],
        "transaction_date": (
            pd.Timestamp("2025-01-01")
            + pd.to_timedelta(
                rng.integers(0, 365, size=records),
                unit="D"
            )
        ).strftime("%Y-%m-%d"),
        "transaction_type": transaction_types,
        "category": rng.choice(
            ["Food", "Travel", "Shopping", "Bills", "Health"],
            size=records
        ),
        "amount": amounts
    })


def generate_unmatched_transactions(seed=42):
    """Create test records that intentionally have no matching account."""

    return pd.DataFrame({
        "transaction_id": [9000001, 9000002],
        "account_id": ["MISSING001", "MISSING002"],
        "transaction_date": ["2025-12-01", "2025-12-02"],
        "transaction_type": ["Expense", "Income"],
        "category": ["Other", "Other"],
        "amount": [500.0, 1000.0]
    })
