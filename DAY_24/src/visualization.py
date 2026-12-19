"""Generate clustering and silhouette visualizations."""

from pathlib import Path

import matplotlib

matplotlib.use("Agg")

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd


def plot_silhouette_scores(scores, output_path):

    frame = pd.DataFrame(scores)

    fig, ax = plt.subplots(figsize=(8, 5))

    ax.plot(
        frame["k"],
        frame["silhouette_score"],
        marker="o"
    )

    best = frame.loc[
        frame["silhouette_score"].idxmax()
    ]

    ax.scatter(
        [best["k"]],
        [best["silhouette_score"]],
        s=90,
        label=f"Selected k={int(best['k'])}"
    )

    ax.set_title(
        "Silhouette Score by Number of Clusters"
    )

    ax.set_xlabel("Number of Clusters (k)")
    ax.set_ylabel("Mean Silhouette Score")

    ax.set_xticks(frame["k"])
    ax.grid(alpha=0.25)
    ax.legend()

    fig.tight_layout()
    fig.savefig(output_path, dpi=150)
    plt.close(fig)


def plot_silhouette_details(
    values,
    labels,
    output_path
):

    fig, ax = plt.subplots(figsize=(9, 6))

    y_lower = 10

    for cluster_id in sorted(np.unique(labels)):

        vals = np.sort(
            values[labels == cluster_id]
        )

        size = len(vals)

        y_upper = y_lower + size

        ax.fill_betweenx(
            np.arange(y_lower, y_upper),
            0,
            vals,
            alpha=0.7
        )

        ax.text(
            -0.05,
            y_lower + size / 2,
            str(cluster_id)
        )

        y_lower = y_upper + 10

    ax.axvline(
        float(np.mean(values)),
        linestyle="--",
        label=f"Average = {np.mean(values):.3f}"
    )

    ax.set_title(
        "Silhouette Plot for Selected Segmentation"
    )

    ax.set_xlabel("Silhouette Coefficient")
    ax.set_ylabel("Cluster")

    ax.legend()

    fig.tight_layout()
    fig.savefig(output_path, dpi=150)
    plt.close(fig)


def plot_cluster_profiles(
    segmented,
    output_path
):

    columns = [
        "attendance_rate",
        "absence_rate",
        "late_rate",
        "recent_attendance_rate",
        "attendance_consistency"
    ]

    profile = (
        segmented.groupby("cluster")[columns]
        .mean()
    )

    ax = profile.plot(
        kind="bar",
        figsize=(10, 6)
    )

    ax.set_title(
        "Average Attendance Behaviour by Student Segment"
    )

    ax.set_xlabel("Cluster")
    ax.set_ylabel("Average Rate / Score")

    ax.set_ylim(0, 1)

    ax.legend(
        title="Feature",
        bbox_to_anchor=(1.02, 1),
        loc="upper left"
    )

    ax.grid(axis="y", alpha=0.25)

    ax.figure.tight_layout()

    ax.figure.savefig(
        output_path,
        dpi=150
    )

    plt.close(ax.figure)
