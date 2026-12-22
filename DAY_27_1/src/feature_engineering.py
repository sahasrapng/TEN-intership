
"""Create synthetic helper variables without target leakage."""

import numpy as np
import pandas as pd


BASE_FEATURES = [
    "monthly_income",
    "age",
    "dependents",
    "rent",
    "debt_payment",
    "financial_discipline",
    "income_volatility",
    "month_index"
]


def engineer_features(data):
    if data.empty:
        raise ValueError("Cannot engineer features from an empty dataset.")

    result = data.copy()

    dates = pd.to_datetime(result["transaction_date"])

    # Date-based helper variables
    result["month_index"] = dates.dt.month
    result["quarter"] = dates.dt.quarter
    result["day_of_week"] = dates.dt.dayofweek
    result["day_of_year"] = dates.dt.dayofyear

    result["month_sin"] = np.sin(
        2 * np.pi * result["month_index"] / 12
    )
    result["month_cos"] = np.cos(
        2 * np.pi * result["month_index"] / 12
    )

    # Financial ratios
    income = result["monthly_income"].clip(lower=1)

    result["rent_to_income_ratio"] = result["rent"] / income
    result["debt_to_income_ratio"] = result["debt_payment"] / income

    result["income_per_dependent"] = (
        income / (result["dependents"] + 1)
    )

    result["disposable_income_estimate"] = (
        income - result["rent"] - result["debt_payment"]
    )

    result["disposable_income_ratio"] = (
        result["disposable_income_estimate"] / income
    )

    # Nonlinear and interaction features
    result["income_squared"] = income ** 2
    result["age_squared"] = result["age"] ** 2

    result["income_discipline_interaction"] = (
        income * result["financial_discipline"]
    )

    result["debt_volatility_interaction"] = (
        result["debt_to_income_ratio"]
        * result["income_volatility"]
    )

    result["dependents_cost_estimate"] = (
        result["dependents"] * 1300
    )

    result["estimated_financial_pressure"] = (
        result["rent_to_income_ratio"]
        + result["debt_to_income_ratio"]
        + result["income_volatility"]
    )

    engineered_features = BASE_FEATURES + [
        "quarter",
        "day_of_week",
        "day_of_year",
        "month_sin",
        "month_cos",
        "rent_to_income_ratio",
        "debt_to_income_ratio",
        "income_per_dependent",
        "disposable_income_estimate",
        "disposable_income_ratio",
        "income_squared",
        "age_squared",
        "income_discipline_interaction",
        "debt_volatility_interaction",
        "dependents_cost_estimate",
        "estimated_financial_pressure"
    ]

    result = result.replace([np.inf, -np.inf], np.nan)

    if result[engineered_features].isnull().any().any():
        raise ValueError("Feature engineering produced invalid values.")

    return result, BASE_FEATURES, engineered_features
