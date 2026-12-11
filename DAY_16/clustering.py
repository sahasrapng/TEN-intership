import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from sklearn.cluster import KMeans
from sklearn.preprocessing import StandardScaler
from sklearn.metrics import silhouette_score, silhouette_samples
from sklearn.decomposition import PCA


FEATURES = [
    "purchase_frequency",
    "average_order_value",
    "total_spend",
    "days_since_last_purchase",
    "discount_usage_rate",
    "returns_rate",
    "average_rating"
]


def validate_data(df):
    if not isinstance(df, pd.DataFrame):
        raise TypeError("Input must be a pandas DataFrame.")

    if df.empty:
        raise ValueError("Customer dataset cannot be empty.")

    required = ["customer_id"] + FEATURES
    missing = set(required) - set(df.columns)

    if missing:
        raise ValueError(f"Missing columns: {sorted(missing)}")

    if df["customer_id"].isnull().any():
        raise ValueError("Customer IDs cannot be missing.")

    if df["customer_id"].duplicated().any():
        raise ValueError("Customer IDs must be unique.")

    for column in FEATURES:
        values = pd.to_numeric(df[column], errors="coerce")

        if values.isnull().any():
            raise ValueError(f"{column} contains invalid values.")

        if not np.isfinite(values.to_numpy(dtype=float)).all():
            raise ValueError(f"{column} contains non-finite values.")

        df[column] = values

    if (df["purchase_frequency"] < 0).any():
        raise ValueError("Purchase frequency cannot be negative.")

    if (df["average_order_value"] <= 0).any():
        raise ValueError("Average order value must be positive.")

    if (df["total_spend"] < 0).any():
        raise ValueError("Total spend cannot be negative.")

    if not df["days_since_last_purchase"].between(0, 365).all():
        raise ValueError("Recency must be between 0 and 365.")

    for column in ["discount_usage_rate", "returns_rate"]:
        if not df[column].between(0, 1).all():
            raise ValueError(f"{column} must be between 0 and 1.")

    if not df["average_rating"].between(1, 5).all():
        raise ValueError("Average rating must be between 1 and 5.")

    return df


def prepare_features(df):
    validate_data(df)
    return df[FEATURES].copy()


def find_optimal_clusters(
    scaled_data,
    min_clusters=2,
    max_clusters=6,
    sample_size=3000,
    seed=42
):
    if min_clusters < 2:
        raise ValueError("Minimum clusters must be at least 2.")

    if max_clusters < min_clusters:
        raise ValueError("Maximum clusters must be >= minimum clusters.")

    if len(scaled_data) <= max_clusters:
        raise ValueError("Not enough records for requested cluster range.")

    if sample_size < 2:
        raise ValueError("Silhouette sample size must be at least 2.")

    scores = {}
    models = {}

    for k in range(min_clusters, max_clusters + 1):
        model = KMeans(
            n_clusters=k,
            random_state=seed,
            n_init=10
        )

        labels = model.fit_predict(scaled_data)

        unique_labels = np.unique(labels)

        if len(unique_labels) < 2:
            continue

        score = silhouette_score(
            scaled_data,
            labels,
            sample_size=min(sample_size, len(scaled_data)),
            random_state=seed
        )

        scores[k] = float(score)
        models[k] = model

    if not scores:
        raise ValueError("Unable to calculate valid silhouette scores.")

    best_k = max(scores, key=scores.get)

    return best_k, scores, models[best_k]


def save_silhouette_plot(scores, output_path):
    plt.figure(figsize=(9, 5))

    cluster_counts = list(scores.keys())
    silhouette_values = list(scores.values())

    plt.plot(
        cluster_counts,
        silhouette_values,
        marker="o"
    )

    plt.xticks(cluster_counts)
    plt.xlabel("Number of Clusters (K)")
    plt.ylabel("Silhouette Score")
    plt.title("Silhouette Analysis for Optimal Customer Clusters")
    plt.grid(True, alpha=0.3)
    plt.tight_layout()
    plt.savefig(output_path, dpi=150)
    plt.close()


def save_cluster_silhouette_plot(
    scaled_data,
    labels,
    output_path,
    seed=42,
    sample_size=3000
):
    rng = np.random.default_rng(seed)
    sample_count = min(sample_size, len(scaled_data))

    indices = rng.choice(
        len(scaled_data),
        size=sample_count,
        replace=False
    )

    sample_data = scaled_data[indices]
    sample_labels = labels[indices]

    values = silhouette_samples(sample_data, sample_labels)

    unique_labels = np.unique(sample_labels)

    plt.figure(figsize=(10, 7))

    y_lower = 10

    for cluster in unique_labels:
        cluster_values = np.sort(values[sample_labels == cluster])
        size = len(cluster_values)
        y_upper = y_lower + size

        plt.fill_betweenx(
            np.arange(y_lower, y_upper),
            0,
            cluster_values,
            alpha=0.7
        )

        plt.text(-0.05, y_lower + size / 2, str(cluster))
        y_lower = y_upper + 10

    plt.xlabel("Silhouette Coefficient")
    plt.ylabel("Customer Cluster")
    plt.title("Customer Cluster Silhouette Plot")
    plt.axvline(
        np.mean(values),
        color="red",
        linestyle="--",
        label="Average silhouette score"
    )
    plt.legend()
    plt.tight_layout()
    plt.savefig(output_path, dpi=150)
    plt.close()


def save_pca_plot(scaled_data, labels, output_path):
    pca = PCA(n_components=2)
    transformed = pca.fit_transform(scaled_data)

    plt.figure(figsize=(9, 6))

    scatter = plt.scatter(
        transformed[:, 0],
        transformed[:, 1],
        c=labels,
        cmap="viridis",
        s=8,
        alpha=0.6
    )

    plt.xlabel("Principal Component 1")
    plt.ylabel("Principal Component 2")
    plt.title("Customer Segments – PCA Visualization")
    plt.colorbar(scatter, label="Cluster")
    plt.tight_layout()
    plt.savefig(output_path, dpi=150)
    plt.close()


def run_clustering(
    df,
    min_clusters=2,
    max_clusters=6,
    sample_size=3000,
    seed=42,
    plot_directory="plots"
):
    validated = validate_data(df.copy())

    features = prepare_features(validated)

    scaler = StandardScaler()
    scaled_data = scaler.fit_transform(features)

    best_k, scores, best_model = find_optimal_clusters(
        scaled_data,
        min_clusters,
        max_clusters,
        sample_size,
        seed
    )

    labels = best_model.predict(scaled_data)

    result = validated.copy()
    result["cluster"] = labels

    plot_directory = str(plot_directory)

    from pathlib import Path
    output_dir = Path(plot_directory)
    output_dir.mkdir(parents=True, exist_ok=True)

    save_silhouette_plot(
        scores,
        output_dir / "silhouette_scores.png"
    )

    save_cluster_silhouette_plot(
        scaled_data,
        labels,
        output_dir / "cluster_silhouette.png",
        seed,
        sample_size
    )

    save_pca_plot(
        scaled_data,
        labels,
        output_dir / "customer_segments_pca.png"
    )

    summary = (
        result.groupby("cluster")[FEATURES]
        .mean()
        .round(2)
        .to_dict(orient="index")
    )

    report = {
        "optimal_clusters": int(best_k),
        "silhouette_scores": scores,
        "cluster_sizes": {
            str(key): int(value)
            for key, value in result["cluster"].value_counts().items()
        },
        "cluster_profiles": summary
    }

    return result, report
