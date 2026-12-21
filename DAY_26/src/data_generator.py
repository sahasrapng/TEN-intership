import numpy as np
import pandas as pd


def generate_dirty_transactions(records=70000, seed=42):
    """Generate reproducible financial transactions with dirty data."""

    if not isinstance(records, int) or isinstance(records, bool) or records < 100:
        raise ValueError("records must be an integer greater than or equal to 100")

    rng = np.random.default_rng(seed)

    accounts = rng.choice(
        ["ACC001", "ACC002", "ACC003", "ACC004", "ACC005"],
        size=records
    )

    dates = pd.Timestamp("2025-01-01") + pd.to_timedelta(
        rng.integers(0, 365, size=records), unit="D"
    )

    categories = rng.choice(
        ["Food", "Travel", "Shopping", "Bills", "Health"],
        size=records
    )

    payment_methods = rng.choice(
        ["UPI", "Cash", "Card", "Net Banking"],
        size=records
    )

    amounts = rng.normal(1500, 700, records)
    amounts = np.abs(amounts).round(2)

    balances = rng.normal(25000, 8000, records).round(2)

    transaction_types = rng.choice(
        ["Income", "Expense"],
        size=records,
        p=[0.25, 0.75]
    )

    df = pd.DataFrame({
        "transaction_id": [f"TXN{i:07d}" for i in range(records)],
        "account_id": accounts,
        "date": dates,
        "category": categories,
        "payment_method": payment_methods,
        "transaction_type": transaction_types,
        "amount": amounts,
        "balance": balances
    })

    # Introduce missing values.
    for column in ["amount", "balance", "category", "payment_method"]:
        indexes = rng.choice(
            records,
            size=max(1, int(records * 0.04)),
            replace=False
        )
        df.loc[indexes, column] = np.nan

    # Introduce duplicate transactions.
    duplicate_count = max(1, int(records * 0.01))
    duplicates = df.sample(
        n=duplicate_count,
        random_state=seed
    )
    df = pd.concat([df, duplicates], ignore_index=True)

    # Introduce invalid values.
    invalid_indexes = rng.choice(
        len(df),
        size=max(1, int(len(df) * 0.005)),
        replace=False
    )

    df.loc[invalid_indexes, "amount"] = -999

    # Introduce extreme outliers.
    outlier_indexes = rng.choice(
        len(df),
        size=max(1, int(len(df) * 0.002)),
        replace=False
    )

    df.loc[outlier_indexes, "amount"] = 1000000

    # Introduce inconsistent category labels.
    category_indexes = rng.choice(
        len(df),
        size=max(1, int(len(df) * 0.01)),
        replace=False
    )

    df.loc[category_indexes, "category"] = " food "

    return df
