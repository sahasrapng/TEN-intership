
import numpy as np
import pandas as pd
import matplotlib

matplotlib.use("Agg")

import matplotlib.pyplot as plt

from sklearn.cluster import MiniBatchKMeans
from sklearn.metrics import silhouette_score
from sklearn.preprocessing import StandardScaler

from src.validation import FEATURES, validate_customers


def segment_customers(
    df,
    min_clusters=2,
    max_clusters=8,
    sample_size=4000,
    random_state=42,
    batch_size=2048,
    max_iter=100
):

    validate_customers(df)

    if min_clusters < 2 or max_clusters < min_clusters:
        raise ValueError("Invalid cluster range")

    if sample_size < 100 or batch_size < 1 or max_iter < 1:
        raise ValueError("Invalid segmentation settings")

    if len(df) <= max_clusters:
        raise ValueError("Not enough customer records")

    scaler = StandardScaler()

    scaled = scaler.fit_transform(
        df[FEATURES].astype("float64")
    )

    rng = np.random.default_rng(random_state)

    sample_idx = rng.choice(
        len(df),
        size=min(sample_size, len(df)),
        replace=False
    )

    sample = scaled[sample_idx]

    scores = {}

    # Evaluate different cluster sizes
    for k in range(min_clusters, max_clusters + 1):

        model = MiniBatchKMeans(
            n_clusters=k,
            random_state=random_state,
            batch_size=batch_size,
            max_iter=max_iter,
            n_init=3
        )

        labels = model.fit_predict(sample)

        if len(np.unique(labels)) < 2:
            continue

        score = silhouette_score(
            sample,
            labels
        )

        scores[k] = float(score)

    if not scores:
        raise RuntimeError("No valid silhouette scores")

    # Select optimal cluster count
    optimal_k = max(scores, key=scores.get)

    # Train final model on all records
    final_model = MiniBatchKMeans(
        n_clusters=optimal_k,
        random_state=random_state,
        batch_size=batch_size,
        max_iter=max_iter,
        n_init=3
    )

    final_labels = final_model.fit_predict(scaled)

    result = df.copy()
    result["cluster"] = final_labels

    return result, scores, optimal_k


def save_silhouette_plot(scores, output_path):

    if not scores:
        raise ValueError("No scores available")

    fig, ax = plt.subplots(figsize=(9, 5))

    ks = list(scores.keys())
    values = [scores[k] for k in ks]

    ax.plot(ks, values, marker="o")

    best_k = max(scores, key=scores.get)

    ax.axvline(
        best_k,
        linestyle="--",
        label=f"Selected k = {best_k}"
    )

    ax.set_title("Silhouette Analysis")
    ax.set_xlabel("Number of Clusters")
    ax.set_ylabel("Silhouette Score")
    ax.set_xticks(ks)

    ax.grid(True, alpha=0.25)
    ax.legend()

    fig.tight_layout()
    fig.savefig(output_path, dpi=150)
    plt.close(fig)
