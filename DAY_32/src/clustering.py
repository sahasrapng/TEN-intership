import json
from pathlib import Path

import matplotlib
matplotlib.use("Agg")

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

from sklearn.cluster import KMeans
from sklearn.metrics import silhouette_score, silhouette_samples
from sklearn.preprocessing import StandardScaler


FEATURES = [
    "applications",
    "profile_views",
    "experience_years",
    "expected_salary",
    "inactive_days",
    "saved_jobs",
    "skills_count",
    "response_rate",
]


def run_clustering(
    df,
    min_clusters=2,
    max_clusters=8,
    sample_size=5000,
    random_seed=42,
):
    if len(df) < 3:
        raise ValueError("At least 3 customers are required")

    if min_clusters < 2:
        raise ValueError("min_clusters must be at least 2")

    if max_clusters < min_clusters:
        raise ValueError("max_clusters must be >= min_clusters")

    if max_clusters >= len(df):
        raise ValueError("max_clusters must be smaller than record count")

    if sample_size < 3:
        raise ValueError("sample_size must be at least 3")

    missing = set(FEATURES) - set(df.columns)
    if missing:
        raise ValueError(f"Missing clustering features: {sorted(missing)}")

    X = df[FEATURES].astype(float)

    if not np.isfinite(X.to_numpy()).all():
        raise ValueError("Clustering features contain invalid values")

    scaler = StandardScaler()
    scaled = scaler.fit_transform(X)

    rng = np.random.default_rng(random_seed)
    sample_count = min(sample_size, len(df))
    sample_indices = rng.choice(
        len(df), size=sample_count, replace=False
    )
    sample = scaled[sample_indices]

    scores = {}

    # Evaluate candidate cluster counts on a representative sample.
    for k in range(min_clusters, max_clusters + 1):
        model = KMeans(
            n_clusters=k,
            random_state=random_seed,
            n_init=10,
        )
        labels = model.fit_predict(sample)

        if len(np.unique(labels)) < 2:
            continue

        score = silhouette_score(sample, labels)
        scores[str(k)] = round(float(score), 6)

    if not scores:
        raise ValueError("Could not calculate valid silhouette scores")

    best_k = int(max(scores, key=scores.get))

    # Fit the final model against the complete dataset.
    final_model = KMeans(
        n_clusters=best_k,
        random_state=random_seed,
        n_init=10,
    )

    final_labels = final_model.fit_predict(scaled)

    result = df.copy()
    result["cluster"] = final_labels

    # Calculate silhouette values on a sample to avoid expensive
    # all-pairs calculations over the entire 100,000-row dataset.
    sampled_labels = final_labels[sample_indices]

    if len(np.unique(sampled_labels)) < 2:
        raise ValueError("Sample does not contain enough clusters")

    sample_values = silhouette_samples(sample, sampled_labels)

    cluster_summary = (
        result.groupby("cluster")[FEATURES]
        .mean()
        .round(2)
        .to_dict(orient="index")
    )

    metrics = {
        "records_processed": int(len(result)),
        "best_cluster_count": best_k,
        "silhouette_scores": scores,
        "best_silhouette_score": scores[str(best_k)],
        "sample_size_for_silhouette": int(sample_count),
        "cluster_sizes": {
            str(int(key)): int(value)
            for key, value in result["cluster"].value_counts().sort_index().items()
        },
        "cluster_profiles": cluster_summary,
    }

    return result, metrics, sample_values, sampled_labels


def save_plots(scores, sample_values, sample_labels, silhouette_path, score_path):
    Path(silhouette_path).parent.mkdir(parents=True, exist_ok=True)
    Path(score_path).parent.mkdir(parents=True, exist_ok=True)

    # Silhouette score comparison for candidate cluster counts.
    ks = [int(k) for k in scores]
    values = [scores[str(k)] for k in ks]

    plt.figure(figsize=(9, 5))
    plt.plot(ks, values, marker="o")
    plt.xticks(ks)
    plt.xlabel("Number of clusters (k)")
    plt.ylabel("Mean silhouette score")
    plt.title("Silhouette Score by Cluster Count")
    plt.grid(True, alpha=0.3)
    plt.tight_layout()
    plt.savefig(score_path, dpi=150)
    plt.close()

    # Silhouette plot for the selected final model.
    plt.figure(figsize=(10, 7))
    y_lower = 10

    for cluster_id in sorted(np.unique(sample_labels)):
        values = sample_values[sample_labels == cluster_id]
        values.sort()

        size = len(values)
        y_upper = y_lower + size

        plt.fill_betweenx(
            np.arange(y_lower, y_upper),
            0,
            values,
            alpha=0.7,
        )
        plt.text(-0.05, y_lower + size / 2, str(cluster_id))
        y_lower = y_upper + 10

    plt.axvline(
        np.mean(sample_values),
        linestyle="--",
        label="Average silhouette score",
    )
    plt.xlabel("Silhouette coefficient")
    plt.ylabel("Sampled customers grouped by cluster")
    plt.title("Silhouette Plot for Selected Clusters")
    plt.legend()
    plt.tight_layout()
    plt.savefig(silhouette_path, dpi=150)
    plt.close()


def save_metrics(metrics, output_path):
    path = Path(output_path)
    path.parent.mkdir(parents=True, exist_ok=True)

    with path.open("w", encoding="utf-8") as file:
        json.dump(metrics, file, indent=4)
