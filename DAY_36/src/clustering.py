import time
import numpy as np
import pandas as pd

from sklearn.cluster import MiniBatchKMeans
from sklearn.metrics import silhouette_score


def find_optimal_clusters(
    scaled_data,
    min_clusters=2,
    max_clusters=8,
    sample_size=5000,
    random_seed=42,
    batch_size=2048,
    max_iter=100,
    n_init=3
):
    if not isinstance(scaled_data, np.ndarray):
        scaled_data = np.asarray(scaled_data)

    if scaled_data.ndim != 2 or scaled_data.shape[0] < 3:
        raise ValueError("Clustering data must be a 2D array with at least 3 rows.")

    if not np.isfinite(scaled_data).all():
        raise ValueError("Clustering data contains non-finite values.")

    if min_clusters < 2 or max_clusters <= min_clusters:
        raise ValueError("Invalid cluster range.")

    if max_clusters >= len(scaled_data):
        raise ValueError("Maximum clusters must be smaller than record count.")

    if sample_size < 2:
        raise ValueError("sample_size must be at least 2.")

    rng = np.random.default_rng(random_seed)
    actual_sample_size = min(sample_size, len(scaled_data))

    sample_indices = rng.choice(
        len(scaled_data),
        size=actual_sample_size,
        replace=False
    )
    sample = scaled_data[sample_indices]

    results = []
    best_score = -1
    best_model = None
    best_labels = None

    for k in range(min_clusters, max_clusters + 1):
        start = time.perf_counter()

        model = MiniBatchKMeans(
            n_clusters=k,
            random_state=random_seed,
            batch_size=batch_size,
            max_iter=max_iter,
            n_init=n_init
        )

        labels = model.fit_predict(scaled_data)
        sample_labels = labels[sample_indices]

        score = silhouette_score(sample, sample_labels)

        elapsed = time.perf_counter() - start

        results.append({
            "clusters": k,
            "silhouette_score": float(score),
            "execution_seconds": round(elapsed, 4)
        })

        if score > best_score:
            best_score = score
            best_model = model
            best_labels = labels.copy()

    results_df = pd.DataFrame(results)

    return best_model, best_labels, results_df
