
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")

import matplotlib.pyplot as plt
import seaborn as sns

from sklearn.cluster import MiniBatchKMeans, KMeans
from sklearn.preprocessing import StandardScaler
from sklearn.metrics import silhouette_score, silhouette_samples


REQUIRED_COLUMNS = [
    "customer_id",
    "order_count",
    "average_order_value",
    "total_spend",
    "average_delivery_time",
    "customer_rating",
    "discount_usage_rate",
    "late_delivery_rate",
    "days_since_last_order"
]

FEATURE_COLUMNS = [
    "order_count",
    "average_order_value",
    "total_spend",
    "average_delivery_time",
    "customer_rating",
    "discount_usage_rate",
    "late_delivery_rate",
    "days_since_last_order",
    "average_spend_per_order",
    "spending_per_active_day"
]


def validate_data(df):
    if not isinstance(df, pd.DataFrame):
        raise TypeError("Input must be a pandas DataFrame.")

    if df.empty:
        raise ValueError("Dataset cannot be empty.")

    missing = set(REQUIRED_COLUMNS) - set(df.columns)

    if missing:
        raise ValueError(f"Missing columns: {sorted(missing)}")

    if df["customer_id"].isna().any():
        raise ValueError("Customer IDs cannot be missing.")

    if df["customer_id"].duplicated().any():
        raise ValueError("Duplicate customer IDs found.")

    numeric_columns = REQUIRED_COLUMNS[1:]

    for column in numeric_columns:
        df[column] = pd.to_numeric(df[column], errors="raise")

    values = df[numeric_columns].to_numpy(dtype=float)

    if not np.isfinite(values).all():
        raise ValueError("Dataset contains missing or infinite values.")

    if (df["order_count"] < 1).any():
        raise ValueError("Order count must be at least 1.")

    if (df["average_order_value"] <= 0).any():
        raise ValueError("Order value must be positive.")

    if (df["total_spend"] < 0).any():
        raise ValueError("Total spend cannot be negative.")

    if (df["average_delivery_time"] <= 0).any():
        raise ValueError("Delivery time must be positive.")

    if not df["customer_rating"].between(1, 5).all():
        raise ValueError("Customer ratings must be between 1 and 5.")

    for column in ["discount_usage_rate", "late_delivery_rate"]:
        if not df[column].between(0, 1).all():
            raise ValueError(f"{column} must be between 0 and 1.")

    if (df["days_since_last_order"] < 0).any():
        raise ValueError("Days since last order cannot be negative.")

    if len(df) < 10:
        raise ValueError("At least 10 customer records are required.")

    return True


def engineer_features(df):
    validate_data(df)

    data = df.copy()

    data["average_spend_per_order"] = (
        data["total_spend"] / data["order_count"]
    )

    data["spending_per_active_day"] = (
        data["total_spend"] /
        (data["days_since_last_order"] + 1)
    )

    features = data[FEATURE_COLUMNS].copy()

    if not np.isfinite(features.to_numpy()).all():
        raise ValueError("Feature engineering produced invalid values.")

    return features


def find_optimal_clusters(
    scaled_data,
    min_clusters=2,
    max_clusters=7,
    sample_size=3000,
    random_state=42
):
    n_samples = len(scaled_data)

    if min_clusters < 2:
        raise ValueError("Minimum cluster count must be at least 2.")

    if max_clusters < min_clusters:
        raise ValueError("Maximum clusters must be >= minimum clusters.")

    if n_samples <= max_clusters:
        raise ValueError("Not enough records for requested cluster counts.")

    rng = np.random.default_rng(random_state)

    sample_indices = rng.choice(
        n_samples,
        size=min(sample_size, n_samples),
        replace=False
    )

    sample = scaled_data[sample_indices]

    results = []

    for k in range(min_clusters, max_clusters + 1):
        model = KMeans(
            n_clusters=k,
            random_state=random_state,
            n_init=10
        )

        model.fit(sample)

        score = silhouette_score(
            sample,
            model.labels_
        )

        results.append({
            "clusters": k,
            "silhouette_score": float(score)
        })

    results_df = pd.DataFrame(results)

    best_k = int(
        results_df.loc[
            results_df["silhouette_score"].idxmax(),
            "clusters"
        ]
    )

    return best_k, results_df, sample, random_state


def plot_silhouette(
    scaled_sample,
    best_k,
    random_state,
    output_file
):
    model = KMeans(
        n_clusters=best_k,
        random_state=random_state,
        n_init=10
    )

    labels = model.fit_predict(scaled_sample)

    sample_scores = silhouette_samples(
        scaled_sample,
        labels
    )

    plt.figure(figsize=(10, 7))

    y_lower = 10

    for cluster_id in range(best_k):
        values = sample_scores[labels == cluster_id]
        values.sort()

        size = len(values)
        y_upper = y_lower + size

        plt.fill_betweenx(
            np.arange(y_lower, y_upper),
            0,
            values,
            alpha=0.7
        )

        plt.text(-0.05, y_lower + size / 2, str(cluster_id))

        y_lower = y_upper + 10

    plt.axvline(
        np.mean(sample_scores),
        linestyle="--",
        label="Average silhouette score"
    )

    plt.title(f"Silhouette Plot - {best_k} Clusters")
    plt.xlabel("Silhouette Coefficient")
    plt.ylabel("Customer Cluster")
    plt.legend()
    plt.tight_layout()
    plt.savefig(output_file)
    plt.close()


def run_clustering(df, output_dir, config):
    validate_data(df)

    output_dir.mkdir(parents=True, exist_ok=True)

    features = engineer_features(df)

    scaler = StandardScaler()
    scaled_data = scaler.fit_transform(features)

    best_k, scores, sample, random_state = find_optimal_clusters(
        scaled_data,
        config.MIN_CLUSTERS,
        config.MAX_CLUSTERS,
        config.SILHOUETTE_SAMPLE_SIZE,
        config.RANDOM_STATE
    )

    final_model = MiniBatchKMeans(
        n_clusters=best_k,
        random_state=random_state,
        batch_size=1024,
        n_init=10,
        max_iter=200
    )

    labels = final_model.fit_predict(scaled_data)

    result = df.copy()
    result["customer_segment"] = labels

    summary = result.groupby("customer_segment").agg(
        customer_count=("customer_id", "count"),
        average_orders=("order_count", "mean"),
        average_spend=("total_spend", "mean"),
        average_rating=("customer_rating", "mean"),
        average_delivery_time=("average_delivery_time", "mean"),
        average_discount_usage=("discount_usage_rate", "mean")
    ).round(2)

    result.to_csv(
        output_dir / "customer_segments.csv",
        index=False
    )

    summary.to_csv(
        output_dir / "cluster_summary.csv"
    )

    scores.to_csv(
        output_dir / "silhouette_scores.csv",
        index=False
    )

    plot_silhouette(
        sample,
        best_k,
        random_state,
        output_dir / "silhouette_plot.png"
    )

    plt.figure(figsize=(9, 5))
    sns.lineplot(
        data=scores,
        x="clusters",
        y="silhouette_score",
        marker="o"
    )
    plt.title("Optimal Customer Cluster Selection")
    plt.xlabel("Number of Clusters")
    plt.ylabel("Silhouette Score")
    plt.tight_layout()
    plt.savefig(output_dir / "cluster_comparison.png")
    plt.close()

    plt.figure(figsize=(9, 6))
    sns.scatterplot(
        data=result,
        x="order_count",
        y="total_spend",
        hue="customer_segment",
        palette="viridis",
        alpha=0.6
    )
    plt.title("Food Delivery Customer Segments")
    plt.tight_layout()
    plt.savefig(output_dir / "customer_clusters.png")
    plt.close()

    return best_k, scores, summary
