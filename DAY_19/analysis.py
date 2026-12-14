import json
from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd
from scipy.stats import f_oneway
BASE_DIR = Path(__file__).resolve().parent
REQUIRED_COLUMNS = {
    "order_id",
    "delivery_zone",
    "distance_km",
    "order_value",
    "delivery_time",
    "restaurant_rating",
    "payment_method"
}
def validate_data(data):
    if data is None or data.empty:
        raise ValueError("Dataset cannot be empty.")
    missing = REQUIRED_COLUMNS - set(data.columns)
    if missing:
        raise ValueError(f"Missing columns: {sorted(missing)}")
    numeric_columns = [
        "order_id",
        "distance_km",
        "order_value",
        "delivery_time",
        "restaurant_rating"
    ]
    for column in numeric_columns:
        if not pd.api.types.is_numeric_dtype(data[column]):
            raise ValueError(f"{column} must contain numeric values.")
        if not data[column].map(
            lambda value: pd.notna(value) and abs(value) != float("inf")
        ).all():
            raise ValueError(f"{column} contains invalid numeric values.")
    if (data["distance_km"] <= 0).any():
        raise ValueError("Distance must be positive.")
    if (data["delivery_time"] <= 0).any():
        raise ValueError("Delivery time must be positive.")
    if (data["order_value"] < 0).any():
        raise ValueError("Order value cannot be negative.")
    if data["delivery_zone"].isna().any():
        raise ValueError("Delivery zones cannot be missing.")
def create_scatter_plots(data, plots_dir):
    plots_dir.mkdir(parents=True, exist_ok=True)
    plt.figure(figsize=(8, 5))
    plt.scatter(
        data["distance_km"],
        data["delivery_time"],
        alpha=0.35
    )
    plt.xlabel("Distance (km)")
    plt.ylabel("Delivery Time (minutes)")
    plt.title("Distance vs Delivery Time")
    plt.tight_layout()
    plt.savefig(plots_dir / "distance_vs_delivery.png")
    plt.close()
    plt.figure(figsize=(8, 5))
    plt.scatter(
        data["order_value"],
        data["delivery_time"],
        alpha=0.35
    )
    plt.xlabel("Order Value")
    plt.ylabel("Delivery Time (minutes)")
    plt.title("Order Value vs Delivery Time")
    plt.tight_layout()
    plt.savefig(plots_dir / "order_value_vs_delivery.png")
    plt.close()
def create_boxplots(data, plots_dir):
    plots_dir.mkdir(parents=True, exist_ok=True)
    plt.figure(figsize=(8, 5))
    data.boxplot(
        column="delivery_time",
        by="delivery_zone")
    plt.title("Delivery Time Distribution by Zone")
    plt.suptitle("")
    plt.xlabel("Delivery Zone")
    plt.ylabel("Delivery Time (minutes)")
    plt.tight_layout()
    plt.savefig(plots_dir / "delivery_time_boxplot.png")
    plt.close()
    plt.figure(figsize=(8, 5))
    data.boxplot(
        column="order_value",
        by="payment_method"
    )
    plt.title("Order Value Distribution by Payment Method")
    plt.suptitle("")
    plt.xlabel("Payment Method")
    plt.ylabel("Order Value")
    plt.tight_layout()
    plt.savefig(plots_dir / "order_value_boxplot.png")
    plt.close()
def calculate_skewness(data):
    columns = ["delivery_time", "order_value", "distance_km"]
    return data[columns].skew().to_dict()
def run_anova(data, significance_level=0.05):
    groups = [
        group["delivery_time"].to_numpy()
        for _, group in data.groupby("delivery_zone")
    ]
    if len(groups) < 2 or any(len(group) < 2 for group in groups):
        raise ValueError("ANOVA requires at least two groups with two observations each.")
    f_statistic, p_value = f_oneway(*groups)
    if pd.isna(f_statistic) or pd.isna(p_value):
        raise ValueError("ANOVA could not produce a valid result.")
    conclusion = (
        "Significant difference between group means."
        if p_value < significance_level
        else "No statistically significant difference between group means."
    )
    return {
        "f_statistic": float(f_statistic),
        "p_value": float(p_value),
        "significance_level": significance_level,
        "conclusion": conclusion
    }
def run_analysis(data, config):
    validate_data(data)
    plots_dir = BASE_DIR / config["plots_dir"]
    output_dir = BASE_DIR / config["output_dir"]
    output_dir.mkdir(parents=True, exist_ok=True)
    create_scatter_plots(data, plots_dir)
    create_boxplots(data, plots_dir)
    skewness = calculate_skewness(data)
    anova_result = run_anova(
        data,
        config["significance_level"]
    )
    return {
        "record_count": len(data),
        "skewness": skewness,
        "anova": anova_result
    }
def save_report(results, output_dir):
    output_dir.mkdir(parents=True, exist_ok=True)
    report_path = output_dir / "analysis_report.txt"
    with report_path.open("w", encoding="utf-8") as file:
        file.write("FOOD DELIVERY TRACKER - LEVEL 19 REPORT\n")
        file.write("=" * 45 + "\n\n")
        file.write(f"Records analysed: {results['record_count']:,}\n\n")
        file.write("SKEWNESS RESULTS\n")
        file.write("-" * 25 + "\n")
        for column, value in results["skewness"].items():
            file.write(f"{column}: {value:.4f}\n")
        file.write("\nANOVA RESULTS\n")
        file.write("-" * 25 + "\n")
        file.write(
            f"F-statistic: {results['anova']['f_statistic']:.4f}\n"
        )
        file.write(
            f"P-value: {results['anova']['p_value']:.8f}\n"
        )
        file.write(
            f"Significance level: {results['anova']['significance_level']}\n"
        )
        file.write(
            f"Conclusion: {results['anova']['conclusion']}\n"
        )

    return report_path
