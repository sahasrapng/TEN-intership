
"""Generate reproducible synthetic personal finance records."""

import numpy as np
import pandas as pd


def generate_data(records=75000, random_seed=42):
    if not isinstance(records, int) or records < 100:
        raise ValueError("records must be an integer of at least 100.")

    if records > 1_000_000:
        raise ValueError("records cannot exceed 1,000,000.")

    rng = np.random.default_rng(random_seed)

    dates = pd.date_range(
        start="2020-01-01",
        periods=records,
        freq="D"
    )

    monthly_income = np.clip(
        rng.normal(45000, 15000, records),
        12000,
        150000
    )

    age = rng.integers(21, 61, records)
    dependents = rng.integers(0, 5, records)

    rent = np.clip(
        monthly_income * rng.uniform(0.10, 0.32, records),
        2000,
        40000
    )

    debt_payment = np.clip(
        monthly_income * rng.uniform(0.00, 0.25, records),
        0,
        30000
    )

    financial_discipline = rng.uniform(0.1, 1.0, records)
    income_volatility = rng.uniform(0.02, 0.35, records)

    month = pd.DatetimeIndex(dates).month.to_numpy()

    seasonal_effect = (
        1200 * np.sin(2 * np.pi * month / 12)
    )

    household_cost = dependents * rng.uniform(
        800,
        1800,
        records
    )

    # Target is generated from underlying financial factors.
    # It is not used to construct any input feature.
    savings = (
        monthly_income * (
            0.06 + 0.28 * financial_discipline
        )
        - rent * 0.18
        - debt_payment * 0.30
        - household_cost
        - monthly_income * income_volatility * 0.12
        + seasonal_effect
        + rng.normal(0, 1800, records)
    )

    data = pd.DataFrame({
        "transaction_date": dates,
        "monthly_income": monthly_income.round(2),
        "age": age,
        "dependents": dependents,
        "rent": rent.round(2),
        "debt_payment": debt_payment.round(2),
        "financial_discipline": financial_discipline.round(4),
        "income_volatility": income_volatility.round(4),
        "monthly_savings": savings.round(2)
    })

    return data
