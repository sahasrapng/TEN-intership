
from pathlib import Path

import pandas as pd
from scipy.stats import f_oneway


BASE_DIR = Path(__file__).resolve().parent


def perform_anova(data, significance_level=0.05):
    if not isinstance(data, pd.DataFrame):
        raise TypeError("Input must be a pandas DataFrame")

    required_columns = [
        "department",
        "wait_time_minutes"
    ]

    if not all(column in data.columns for column in required_columns):
        raise ValueError("Required columns are missing")

    if data.empty:
        raise ValueError("Dataset cannot be empty")

    if data[required_columns].isnull().any().any():
        raise ValueError("Missing values are not allowed")

    if (data["wait_time_minutes"] < 0).any():
        raise ValueError("Waiting times cannot be negative")

    if (
        isinstance(significance_level, bool)
        or not isinstance(significance_level, (int, float))
        or not 0 < significance_level < 1
    ):
        raise ValueError("Significance level must be between 0 and 1")

    groups = [
        group["wait_time_minutes"].to_numpy()
        for _, group in data.groupby("department")
    ]

    if len(groups) < 2:
        raise ValueError("ANOVA requires at least two departments")

    if any(len(group) < 2 for group in groups):
        raise ValueError("Each department needs at least two records")

    f_statistic, p_value = f_oneway(*groups)

    print("\nANOVA RESULTS")
    print("=" * 35)
    print(f"F-statistic: {f_statistic:.4f}")
    print(f"P-value: {p_value:.6f}")

    if p_value < significance_level:
        print("Result: Significant difference between department means.")
    else:
        print("Result: No statistically significant difference found.")

    return f_statistic, p_value


if __name__ == "__main__":
    import json
    from generate_data import generate_dataset, load_config

    dataset = generate_dataset()
    config = load_config()

    perform_anova(
        dataset,
        config["significance_level"]
    )
