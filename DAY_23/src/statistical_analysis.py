
"""Statistical analysis and visualization for attendance data."""

import json
from pathlib import Path

import matplotlib
matplotlib.use("Agg")

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import seaborn as sns

from scipy import stats


def create_scatter_plot(dataframe, output_directory):

    output_directory = Path(output_directory)
    output_directory.mkdir(parents=True, exist_ok=True)

    daily = dataframe.groupby("date", as_index=False).agg(
        attendance_rate=("attended", "mean")
    )

    daily["attendance_rate"] *= 100

    daily["date"] = pd.to_datetime(daily["date"])

    plt.figure(figsize=(12, 6))

    sns.scatterplot(
        data=daily,
        x="date",
        y="attendance_rate",
        alpha=0.7
    )

    sns.regplot(
        data=daily,
        x=np.arange(len(daily)),
        y="attendance_rate",
        scatter=False,
        color="red"
    )

    plt.title("Daily Student Attendance Trends")
    plt.xlabel("Date")
    plt.ylabel("Attendance Rate (%)")
    plt.xticks(rotation=45)
    plt.tight_layout()

    plt.savefig(
        output_directory / "scatter_trends.png",
        dpi=150
    )

    plt.close()

    slope, intercept, r_value, p_value, std_err = (
        stats.linregress(
            np.arange(len(daily)),
            daily["attendance_rate"]
        )
    )

    return {
        "daily_observations": int(len(daily)),
        "trend_slope": round(float(slope), 4),
        "correlation": round(float(r_value), 4),
        "trend_p_value": float(p_value),
        "trend_direction": (
            "Increasing" if slope > 0
            else "Decreasing" if slope < 0
            else "Stable"
        )
    }


def create_boxplot(summary, output_directory):

    output_directory = Path(output_directory)
    output_directory.mkdir(parents=True, exist_ok=True)

    plt.figure(figsize=(11, 6))

    sns.boxplot(
        data=summary,
        x="department",
        y="attendance_percentage"
    )

    plt.title("Department-wise Attendance Distribution")
    plt.xlabel("Department")
    plt.ylabel("Attendance Percentage (%)")
    plt.tight_layout()

    plt.savefig(
        output_directory / "attendance_boxplot.png",
        dpi=150
    )

    plt.close()


def analyze_skewness(summary):

    results = {}

    for department, group in summary.groupby("department"):

        values = group["attendance_percentage"].dropna()

        if len(values) < 3:
            skewness = None
            skew_description = "Insufficient data"
        else:
            skewness = float(stats.skew(values, bias=False))

            if skewness > 0.5:
                skew_description = "Positively skewed"
            elif skewness < -0.5:
                skew_description = "Negatively skewed"
            else:
                skew_description = "Approximately symmetric"

        q1 = float(values.quantile(0.25))
        q3 = float(values.quantile(0.75))
        iqr = q3 - q1

        lower_bound = q1 - 1.5 * iqr
        upper_bound = q3 + 1.5 * iqr

        outliers = values[
            (values < lower_bound) | (values > upper_bound)
        ]

        results[str(department)] = {
            "mean": round(float(values.mean()), 2),
            "median": round(float(values.median()), 2),
            "skewness": (
                round(skewness, 4)
                if skewness is not None else None
            ),
            "skew_description": skew_description,
            "q1": round(q1, 2),
            "q3": round(q3, 2),
            "iqr": round(iqr, 2),
            "outlier_count": int(len(outliers)),
            "outlier_lower_bound": round(lower_bound, 2),
            "outlier_upper_bound": round(upper_bound, 2)
        }

    return results



def run_anova(summary, significance_level=0.05):

    groups = []

    for department, group in summary.groupby("department"):

        values = group["attendance_percentage"].dropna().values

        if len(values) >= 2:
            groups.append((str(department), values))

    if len(groups) < 2:
        raise ValueError(
            "ANOVA requires at least two departments with two observations each."
        )

    arrays = [values for _, values in groups]

    f_statistic, p_value = stats.f_oneway(*arrays)

    # Test equality of group variances.
    levene_stat, levene_p = stats.levene(
        *arrays,
        center="median"
    )

    # Test normality of pooled within-group residuals.
    residuals = np.concatenate([
        values - values.mean() for values in arrays
    ])

    if 3 <= len(residuals) <= 5000:
        shapiro_stat, shapiro_p = stats.shapiro(residuals)
    else:
        shapiro_stat, shapiro_p = None, None

    return {
        "test": "One-way ANOVA",
        "departments_tested": [name for name, _ in groups],
        "group_means": {
            name: round(float(values.mean()), 2)
            for name, values in groups
        },
        "f_statistic": float(f_statistic),
        "p_value": float(p_value),
        "significance_level": significance_level,
        "significant_difference": bool(
            p_value < significance_level
        ),
        "levene_test": {
            "statistic": float(levene_stat),
            "p_value": float(levene_p),
            "equal_variance_assumption_supported": bool(
                levene_p >= significance_level
            )
        },
        "shapiro_wilk_test": {
            "statistic": (
                float(shapiro_stat)
                if shapiro_stat is not None else None
            ),
            "p_value": (
                float(shapiro_p)
                if shapiro_p is not None else None
            ),
            "normality_assumption_supported": (
                bool(shapiro_p >= significance_level)
                if shapiro_p is not None else None
            )
        },
        "conclusion": (
            "Reject the null hypothesis: at least one "
            "department mean differs."
            if p_value < significance_level
            else "Fail to reject the null hypothesis."
        ),
        "null_hypothesis": (
            "All department mean attendance percentages are equal."
        )
    }


def perform_analysis(dataframe, summary, config):

    output_directory = Path(config["plot_directory"])
    output_directory.mkdir(parents=True, exist_ok=True)

    scatter_results = create_scatter_plot(
        dataframe,
        output_directory
    )

    create_boxplot(
        summary,
        output_directory
    )

    skewness_results = analyze_skewness(summary)

    anova_results = run_anova(
        summary,
        float(config["significance_level"])
    )

    results = {
        "record_count": int(len(dataframe)),
        "student_count": int(summary["student_id"].nunique()),
        "scatter_analysis": scatter_results,
        "skewness_analysis": skewness_results,
        "anova_analysis": anova_results,
        "interpretation_note": (
            "ANOVA tests differences in mean attendance percentages. "
            "Check independence, residual normality and variance "
            "homogeneity before relying on its conclusions."
        )
    }

    output_path = Path(config["analysis_file"])
    output_path.parent.mkdir(parents=True, exist_ok=True)

    with output_path.open("w", encoding="utf-8") as file:
        json.dump(results, file, indent=4)

    return results
