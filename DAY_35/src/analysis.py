import json
from pathlib import Path

import matplotlib
matplotlib.use("Agg")

import matplotlib.pyplot as plt
import pandas as pd
from scipy.stats import f_oneway


def validate_data(data):
    required = [
        "event_category",
        "ticket_price",
        "tickets_booked",
        "booking_amount"
    ]

    if data.empty:
        raise ValueError("Dataset cannot be empty")

    missing = set(required) - set(data.columns)

    if missing:
        raise ValueError(f"Missing columns: {missing}")

    if data[required].isnull().any().any():
        raise ValueError("Dataset contains missing values")

    for column in required[1:]:
        if not pd.api.types.is_numeric_dtype(data[column]):
            raise ValueError(f"{column} must be numeric")


def create_scatter_plot(data, output_dir):
    path = Path(output_dir)
    path.mkdir(parents=True, exist_ok=True)

    plt.figure(figsize=(9, 6))

    plt.scatter(
        data["ticket_price"],
        data["tickets_booked"],
        alpha=0.35
    )

    plt.xlabel("Ticket Price")
    plt.ylabel("Tickets Booked")
    plt.title("Ticket Price vs Tickets Booked")
    plt.grid(alpha=0.3)
    plt.tight_layout()

    plt.savefig(path / "scatter_trend.png")
    plt.close()


def create_boxplots(data, output_dir):
    path = Path(output_dir)
    path.mkdir(parents=True, exist_ok=True)

    columns = [
        "ticket_price",
        "booking_amount",
        "tickets_booked"
    ]

    results = {}

    for column in columns:
        values = data[column]

        q1 = float(values.quantile(0.25))
        q3 = float(values.quantile(0.75))
        iqr = q3 - q1

        lower = q1 - 1.5 * iqr
        upper = q3 + 1.5 * iqr

        results[column] = {
            "mean": float(values.mean()),
            "median": float(values.median()),
            "skewness": float(values.skew()),
            "outlier_count": int(
                ((values < lower) | (values > upper)).sum()
            ),
            "q1": q1,
            "q3": q3
        }

        plt.figure(figsize=(8, 5))

        plt.boxplot(values, vert=True)
        plt.title(f"Boxplot: {column}")
        plt.ylabel(column)
        plt.grid(alpha=0.3)
        plt.tight_layout()

        plt.savefig(path / f"boxplot_{column}.png")
        plt.close()

    return results


def perform_anova(data, significance_level=0.05):
    groups = [
        group["booking_amount"].to_numpy()
        for _, group in data.groupby("event_category")
    ]

    if len(groups) < 2:
        raise ValueError("ANOVA requires at least two groups")

    if any(len(group) < 2 for group in groups):
        raise ValueError("Each ANOVA group needs at least two observations")

    f_statistic, p_value = f_oneway(*groups)

    return {
        "f_statistic": float(f_statistic),
        "p_value": float(p_value),
        "significance_level": significance_level,
        "conclusion": (
            "Significant difference between group means"
            if p_value < significance_level
            else "No statistically significant difference detected"
        )
    }


def run_analysis(data, config):
    validate_data(data)

    plots_dir = config["plots_directory"]

    create_scatter_plot(data, plots_dir)

    boxplot_results = create_boxplots(
        data,
        plots_dir
    )

    anova_results = perform_anova(
        data,
        config["significance_level"]
    )

    report = {
        "record_count": len(data),
        "boxplot_analysis": boxplot_results,
        "anova_analysis": anova_results
    }

    report_path = Path(config["analysis_report"])
    report_path.parent.mkdir(parents=True, exist_ok=True)

    with report_path.open("w", encoding="utf-8") as file:
        json.dump(report, file, indent=4)

    return report
