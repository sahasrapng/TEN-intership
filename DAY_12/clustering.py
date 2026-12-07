import pandas as pd
from sklearn.cluster import KMeans
from sklearn.metrics import silhouette_score
def evaluate_clusters(scaled_data, min_clusters=2, max_clusters=6, seed=42):
    if len(scaled_data) < 3:
        raise ValueError("At least three records are required")
    if min_clusters < 2 or max_clusters < min_clusters:
        raise ValueError("Invalid cluster range")
    if max_clusters >= len(scaled_data):
        raise ValueError("Maximum clusters must be less than record count")
    results = []
    models = {}
    for k in range(min_clusters, max_clusters + 1):
        model = KMeans(
            n_clusters=k,
            random_state=seed,
            n_init=10
        )
        labels = model.fit_predict(scaled_data)
        if len(set(labels)) < 2:
            continue
        score = silhouette_score(scaled_data, labels)
        results.append({
            "clusters": k,
            "silhouette_score": score,
            "inertia": model.inertia_
        })
        models[k] = model
    if not results:
        raise ValueError("No valid clustering result was produced")
    return pd.DataFrame(results), models
