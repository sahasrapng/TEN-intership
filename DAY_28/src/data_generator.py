
import numpy as np
import pandas as pd


def generate_customers(records=80000, random_state=42):

    if not isinstance(records, int) or records < 100:
        raise ValueError("Records must be at least 100")

    rng = np.random.default_rng(random_state)

    profiles = rng.choice(
        4,
        size=records,
        p=[0.30, 0.28, 0.24, 0.18]
    )

    income_centers = np.array([
        28000, 52000, 85000, 125000
    ])

    spend_ratios = np.array([
        0.78, 0.62, 0.48, 0.40
    ])

    savings_centers = np.array([
        0.08, 0.18, 0.30, 0.38
    ])

    credit_centers = np.array([
        0.78, 0.55, 0.34, 0.22
    ])

    income = np.clip(
        rng.normal(income_centers[profiles], 9000),
        8000, 250000
    )

    spend = np.clip(
        income * spend_ratios[profiles]
        + rng.normal(0, 5000, records),
        2000, None
    )

    savings = np.clip(
        rng.normal(savings_centers[profiles], 0.07),
        0, 0.8
    )

    credit = np.clip(
        rng.normal(credit_centers[profiles], 0.13),
        0, 1
    )

    age = rng.integers(18, 76, records)

    debt = np.clip(
        income * rng.normal(
            0.35 + credit_centers[profiles], 0.18
        ),
        0, 500000
    )

    return pd.DataFrame({
        "customer_id": [
            f"C{i:06d}" for i in range(1, records + 1)
        ],
        "age": age,
        "monthly_income": income.round(2),
        "monthly_spend": spend.round(2),
        "savings_rate": savings.round(4),
        "credit_utilization": credit.round(4),
        "debt": debt.round(2)
    })
