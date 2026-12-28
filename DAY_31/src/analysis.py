
import json
from pathlib import Path

import matplotlib
matplotlib.use("Agg")

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from scipy.stats import f_oneway, skew


def create_scatter_plots(df, output_dir):
    output_dir = Path(output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)

    # Salary versus applications
    plt.figure(figsize=(10, 6))
    plt.scatter(
        df["salary"],
        df["applications"],
        alpha=0.25,
        s=12
    )
    plt.xlabel("Salary")
    plt.ylabel("Number of Applications")
    plt.title("Salary vs Job Applications")
    plt.grid(alpha=0.2)
    plt.tight_layout()
    plt.savefig(output_dir / "salary_scatter.png")
    plt.close()

    # Posting age versus applications
    plt.figure(figsize=(10, 6))
    plt.scatter(
        df["posted_days_ago"],
        df["applications"],
        alpha=0.25,
        s=12
    )
    plt.xlabel("Days Since Posting")
    plt.ylabel("Number of Applications")
    plt.title("Posting Age vs Applications")
    plt.grid(alpha=0.2)
    plt.tight_layout()
    plt.savefig(output_dir / "posting_trend_scatter.png")
    plt.close()


def create_boxplots(df, output_dir):
    output_dir = Path(output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)

    plt.figure(figsize=(11, 6))

    df.boxplot(
        column="salary",
        by="job_type",
        grid=False
    )

    plt.title("Salary Distribution by Job Type")
    plt.suptitle("")
    plt.xlabel("Job Type")
    plt.ylabel("Salary")
    plt.xticks(rotation=15)
    plt.tight_layout()
    plt.savefig(output_dir / "salary_boxplot.png")
    plt.close()

    plt.figure(figsize=(10, 6))

    df.boxplot(
        column="salary",
        by="experience_level",
        grid=False
    )

    plt.title("Salary Distribution by Experience")
    plt.suptitle("")
    plt.xlabel("Experience Level")
    plt.ylabel("Salary")
    plt.tight_layout()
    plt.savefig(output_dir / "experience_boxplot.png")
    plt.close()


def calculate_skewness(df):
    results = {}

    for category, group in df.groupby("job_type"):
        values = group["salary"].dropna()

        value = float(skew(values, bias=False))

        if value > 0.5:
            interpretation = "Right-skewed"
        elif value < -0.5:
            interpretation = "Left-skewed"
        else:
            interpretation = "Approximately symmetric"

        results[category] = {
            "skewness": value,
            "interpretation": interpretation,
            "median": float(values.median()),
            "mean": float(values.mean()),
            "outlier_count": int(
                (
                    (values < values.quantile(0.25) -
                     1.5 * (values.quantile(0.75) -
                            values.quantile(0.25)))
                    |
                    (values > values.quantile(0.75) +
                     1.5 * (values.quantile(0.75) -
                            values.quantile(0.25)))
                ).sum()
            )
        }

    return results


def run_anova(df, group_column, significance_level=0.05):
    groups = [
        group["salary"].dropna().to_numpy()
        for _, group in df.groupby(group_column)
    ]

    if len(groups) < 2:
        raise ValueError(
            "ANOVA requires at least two groups"
        )

    if any(len(group) < 2 for group in groups):
        raise ValueError(
            "Each ANOVA group must contain at least two records"
        )

    f_statistic, p_value = f_oneway(*groups)

    return {
        "grouping_variable": group_column,
        "group_count": len(groups),
        "f_statistic": float(f_statistic),
        "p_value": float(p_value),
        "significance_level": significance_level,
        "result": (
            "Significant salary differences"
            if p_value < significance_level
            else "No statistically significant salary differences"
        ),
        "reject_null_hypothesis": bool(
            p_value < significance_level
        )
    }


def run_complete_analysis(df, config):
    output_dir = Path(config["report_directory"])
    output_dir.mkdir(parents=True, exist_ok=True)

    create_scatter_plots(df, output_dir)
    create_boxplots(df, output_dir)

    skewness_results = calculate_skewness(df)

    job_type_anova = run_anova(
        df,
        "job_type",
        config["significance_level"]
    )

    experience_anova = run_anova(
        df,
        "experience_level",
        config["significance_level"]
    )

    report = {
        "record_count": len(df),
        "skewness_analysis": skewness_results,
        "anova_by_job_type": job_type_anova,
        "anova_by_experience": experience_anova
    }

    report_path = output_dir / "statistical_report.json"

    with open(report_path, "w", encoding="utf-8") as file:
        json.dump(report, file, indent=4)

    return report
