import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from sklearn.metrics import silhouette_samples
def create_silhouette_plot(scaled_data, labels, cluster_count, output_path):
    sample_scores = silhouette_samples(scaled_data, labels)
    fig, ax = plt.subplots(figsize=(9, 6))
    y_lower = 10
    for cluster in range(cluster_count):
        values = sample_scores[labels == cluster]
        values.sort()
        size = len(values)
        y_upper = y_lower + size
        ax.fill_betweenx(
            np.arange(y_lower, y_upper),
            0,
            values
        )
        ax.text(-0.05, y_lower + size / 2, str(cluster))
        y_lower = y_upper + 10
    ax.set_title(f"Silhouette Plot – {cluster_count} Clusters")
    ax.set_xlabel("Silhouette coefficient")
    ax.set_ylabel("Cluster")
    ax.axvline(
        np.mean(sample_scores),
        linestyle="--",
        label="Average silhouette score"
    )
    ax.legend()
    fig.tight_layout()
    fig.savefig(output_path)
    plt.close(fig)
def create_score_plot(results, output_path):
    fig, ax = plt.subplots(figsize=(8, 5))
    ax.plot(
        results["clusters"],
        results["silhouette_score"],
        marker="o"
    )

    ax.set_title("Optimal Cluster Sizing")
    ax.set_xlabel("Number of clusters")
    ax.set_ylabel("Silhouette score")
    ax.set_xticks(results["clusters"])
    ax.grid(True)
    fig.tight_layout()
    fig.savefig(output_path)
    plt.close(fig)
