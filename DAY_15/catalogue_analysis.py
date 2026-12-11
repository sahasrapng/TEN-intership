
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd
from scipy.stats import skew, f_oneway


REQUIRED_COLUMNS = {
    "product_id",
    "category",
    "price",
    "rating",
    "stock",
    "sales"
}

NUMERIC_COLUMNS = ["price", "rating", "stock", "sales"]


def validate_data(df):
    if not isinstance(df, pd.DataFrame):
        raise TypeError("Input must be a pandas DataFrame")

    if df.empty:
        raise ValueError("Dataset cannot be empty")

    missing = REQUIRED_COLUMNS - set(df.columns)

    if missing:
        raise ValueError(f"Missing columns: {sorted(missing)}")

    if df[list(REQUIRED_COLUMNS)].isnull().any().any():
        raise ValueError("Dataset contains missing values")

    if df["product_id"].duplicated().any():
        raise ValueError("Duplicate product IDs detected")

    for column in NUMERIC_COLUMNS:
        if not pd.api.types.is_numeric_dtype(df[column]):
            raise ValueError(f"{column} must be numeric")

        if not pd.api.types.isfinite(
            df[column].to_numpy(dtype=float)
        ).all():
            raise ValueError(f"{column} contains non-finite values")

    if (df["price"] <= 0).any():
        raise ValueError("Prices must be positive")

    if not df["rating"].between(0, 5).all():
        raise ValueError("Ratings must be between 0 and 5")

    if (df["stock"] < 0).any() or (df["sales"] < 0).any():
        raise ValueError("Stock and sales cannot be negative")

    if df["category"].astype(str).str.strip().eq("").any():
        raise ValueError("Categories cannot be empty")


def create_scatter_plots(df, output_dir):
    pairs = [
        ("price", "sales"),
        ("price", "rating"),
        ("stock", "sales")
    ]

    for x, y in pairs:
        plt.figure(figsize=(8, 5))
        plt.scatter(df[x], df[y], alpha=0.4)
        plt.xlabel(x.title())
        plt.ylabel(y.title())
        plt.title(f"{x.title()} vs {y.title()}")
        plt.tight_layout()
        plt.savefig(output_dir / f"scatter_{x}_{y}.png")
        plt.close()


def create_boxplots(df, output_dir):
    plt.figure(figsize=(10, 6))
    df[NUMERIC_COLUMNS].plot(
        kind="box",
        subplots=True,
        layout=(2, 2),
        figsize=(12, 8),
        sharey=False
    )
    plt.tight_layout()
    plt.savefig(output_dir / "product_boxplots.png")
    plt.close()


def calculate_skewness(df):
    results = {}

    for column in NUMERIC_COLUMNS:
        value = float(skew(df[column], bias=False))

        if value > 0.5:
            interpretation = "Positively skewed"
        elif value < -0.5:
            interpretation = "Negatively skewed"
        else:
            interpretation = "Approximately symmetric"

        results[column] = {
            "skewness": value,
            "interpretation": interpretation
        }

    return results


def perform_anova(df, alpha=0.05):
    results = {}

    for column in ["price", "rating", "sales"]:
        groups = [
            group[column].to_numpy()
            for _, group in df.groupby("category")
        ]

        if len(groups) < 2:
            results[column] = {
                "f_statistic": None,
                "p_value": None,
                "conclusion": "Insufficient categories"
            }
            continue

        if any(len(group) < 2 for group in groups):
            results[column] = {
                "f_statistic": None,
                "p_value": None,
                "conclusion": "Insufficient observations"
            }
            continue

        f_stat, p_value = f_oneway(*groups)

        results[column] = {
            "f_statistic": float(f_stat),
            "p_value": float(p_value),
            "conclusion": (
                "Significant difference"
                if p_value < alpha
                else "No statistically significant difference"
            )
        }

    return results


def run_analysis(df, output_dir, alpha=0.05):
    validate_data(df)

    output_dir.mkdir(parents=True, exist_ok=True)

    create_scatter_plots(df, output_dir)
    create_boxplots(df, output_dir)

    skew_results = calculate_skewness(df)
    anova_results = perform_anova(df, alpha)

    return {
        "record_count": len(df),
        "skewness": skew_results,
        "anova": anova_results
    }
