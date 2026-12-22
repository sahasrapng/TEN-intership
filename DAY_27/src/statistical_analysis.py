
"""Scatter plots, boxplots, skewness and ANOVA."""

from pathlib import Path
import numpy as np
import pandas as pd
from scipy.stats import f_oneway, skew

import matplotlib
matplotlib.use("Agg")

import matplotlib.pyplot as plt
import seaborn as sns

from .validation import validate_finance_data


def calculate_skewness(df):

    validate_finance_data(df)

    rows = []

    for col in ["income", "expenses", "savings"]:

        value = float(
            skew(df[col].to_numpy(dtype=float), bias=False)
        )

        if value > 0.5:
            interpretation = "Positively skewed"

        elif value < -0.5:
            interpretation = "Negatively skewed"

        else:
            interpretation = "Approximately symmetric"

        rows.append({
            "variable": col,
            "skewness": value,
            "interpretation": interpretation
        })

    return pd.DataFrame(rows)


def run_anova(df, alpha=0.05):

    validate_finance_data(df)

    if not 0 < alpha < 1:
        raise ValueError("Alpha must be between 0 and 1")

    groups = [
        group["expenses"].to_numpy(dtype=float)
        for _, group in df.groupby("category", observed=True)
    ]

    if len(groups) < 2 or any(len(g) < 2 for g in groups):
        raise ValueError("ANOVA requires at least two valid groups")

    statistic, p_value = f_oneway(*groups)

    significant = p_value < alpha

    return {
        "test": "One-way ANOVA",
        "f_statistic": float(statistic),
        "p_value": float(p_value),
        "alpha": alpha,
        "significant": bool(significant),
        "conclusion": (
            "At least one category mean differs significantly."
            if significant
            else "Insufficient evidence of a difference."
        ),
        "group_means": (
            df.groupby("category", observed=True)["expenses"]
            .mean()
            .round(2)
            .to_dict()
        )
    }


def create_plots(
    df,
    output_dir,
    sample_size=10000,
    seed=42
):

    validate_finance_data(df)

    output_dir = Path(output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)

    plot_df = df.sample(
        n=min(sample_size, len(df)),
        random_state=seed
    )

    sns.set_theme(style="whitegrid")

    paths = []

    # Scatter plots

    fig, axes = plt.subplots(1, 2, figsize=(13, 5))

    sns.scatterplot(
        data=plot_df,
        x="income",
        y="expenses",
        hue="category",
        alpha=0.55,
        s=18,
        legend=False,
        ax=axes[0]
    )

    axes[0].set_title("Income vs Expenses")

    sns.scatterplot(
        data=plot_df,
        x="income",
        y="savings",
        hue="category",
        alpha=0.55,
        s=18,
        legend=False,
        ax=axes[1]
    )

    axes[1].set_title("Income vs Savings")

    fig.tight_layout()

    path = output_dir / "scatter_trends.png"
    fig.savefig(path, dpi=140)
    plt.close(fig)

    paths.append(str(path))

    # Boxplot

    fig, ax = plt.subplots(figsize=(11, 6))

    sns.boxplot(
        data=plot_df,
        x="category",
        y="expenses",
        ax=ax
    )

    ax.set_title("Expense Distribution by Category")
    ax.tick_params(axis="x", rotation=20)

    fig.tight_layout()

    path = output_dir / "expense_boxplots.png"
    fig.savefig(path, dpi=140)
    plt.close(fig)

    paths.append(str(path))

    return paths
