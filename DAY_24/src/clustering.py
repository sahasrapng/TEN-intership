"""K-Means clustering with silhouette-based optimal k selection."""

import numpy as np

from sklearn.cluster import KMeans
from sklearn.metrics import (
    silhouette_score,
    silhouette_samples
)
from sklearn.preprocessing import StandardScaler


FEATURE_COLUMNS = [
    "attendance_rate",
    "absence_rate",
    "late_rate",
    "leave_rate",
    "recent_attendance_rate",
    "recent_absence_rate",
    "attendance_consistency",
    "longest_absence_streak"
]


def select_and_fit_clusters(
    features,
    min_clusters=2,
    max_clusters=8,
    random_state=42,
    n_init=10,
    max_iter=300,
    silhouette_sample_size=10000
):

    missing = set(FEATURE_COLUMNS) - set(features.columns)

    if missing:
        raise ValueError(
            f"Missing clustering features: {sorted(missing)}"
        )

    matrix = features[FEATURE_COLUMNS].to_numpy(
        dtype=float
    )

    if len(matrix) < 3:
        raise ValueError(
            "At least 3 students are required for clustering."
        )

    if not np.isfinite(matrix).all():
        raise ValueError(
            "Clustering features must be finite."
        )

    if min_clusters < 2 or max_clusters < min_clusters:
        raise ValueError(
            "Cluster range must satisfy "
            "2 <= min_clusters <= max_clusters."
        )

    scaler = StandardScaler()

    scaled = scaler.fit_transform(matrix)

    upper = min(
        max_clusters,
        len(features) - 1
    )

    scores = []
    models = {}

    for k in range(min_clusters, upper + 1):

        model = KMeans(
            n_clusters=k,
            random_state=random_state,
            n_init=n_init,
            max_iter=max_iter
        )

        labels = model.fit_predict(scaled)

        if len(np.unique(labels)) < 2:
            continue

        sample_size = min(
            silhouette_sample_size,
            len(scaled)
        )

        score = silhouette_score(
            scaled,
            labels,
            sample_size=sample_size,
            random_state=random_state
        )

        scores.append({
            "k": k,
            "silhouette_score": float(score),
            "inertia": float(model.inertia_)
        })

        models[k] = (model, labels)

    if not scores:
        raise ValueError(
            "No valid clustering solution could be evaluated."
        )

    best_k = max(
        scores,
        key=lambda row: (
            row["silhouette_score"],
            -row["k"]
        )
    )["k"]

    best_model, best_labels = models[best_k]

    result = features.copy()

    result["cluster"] = best_labels.astype(int)

    # Sample for detailed silhouette visualization.

    detail_size = min(
        silhouette_sample_size,
        len(scaled)
    )

    if detail_size < len(scaled):

        rng = np.random.default_rng(random_state)

        detail_indices = np.sort(
            rng.choice(
                len(scaled),
                detail_size,
                replace=False
            )
        )

    else:
        detail_indices = np.arange(len(scaled))

    detail_values = silhouette_samples(
        scaled[detail_indices],
        best_labels[detail_indices]
    )

    return {
        "result": result,
        "scores": scores,
        "best_k": int(best_k),
        "model": best_model,
        "scaler": scaler,
        "scaled_features": scaled,
        "silhouette_values": detail_values,
        "silhouette_labels": best_labels[detail_indices]
    }
