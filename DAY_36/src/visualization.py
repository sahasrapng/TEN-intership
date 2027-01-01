from pathlib import Path
import matplotlib.pyplot as plt


def plot_silhouette(results, output_path):
    if results.empty:
        raise ValueError("Silhouette results cannot be empty.")

    required = {"clusters", "silhouette_score"}

    if not required.issubset(results.columns):
        raise ValueError("Silhouette results are missing required columns.")

    output = Path(output_path)
    output.parent.mkdir(parents=True, exist_ok=True)

    plt.figure(figsize=(10, 6))
    plt.plot(
        results["clusters"],
        results["silhouette_score"],
        marker="o",
        linewidth=2
    )

    plt.title("Silhouette Analysis – Optimal Customer Clusters")
    plt.xlabel("Number of Clusters")
    plt.ylabel("Silhouette Score")
    plt.xticks(results["clusters"])
    plt.grid(True, alpha=0.3)
    plt.tight_layout()
    plt.savefig(output, dpi=150)
    plt.close()
