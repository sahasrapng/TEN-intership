import json
import time
from pathlib import Path

from src.validation import load_config
from src.data_generator import generate_customers
from src.preprocessing import prepare_features
from src.clustering import find_optimal_clusters
from src.visualization import plot_silhouette


def main():
    total_start = time.perf_counter()

    config = load_config()

    for folder in ["data", "results", "reports"]:
        Path(folder).mkdir(parents=True, exist_ok=True)

    print("Generating customer booking records...")

    generation_start = time.perf_counter()

    customers = generate_customers(
        record_count=config["record_count"],
        random_seed=config["random_seed"]
    )

    generation_time = time.perf_counter() - generation_start

    customers.to_csv(config["data_file"], index=False)

    print(f"Generated {len(customers):,} customer records.")

    print("Preparing customer features...")

    preprocessing_start = time.perf_counter()

    scaled_data, scaler = prepare_features(customers)

    preprocessing_time = time.perf_counter() - preprocessing_start

    print("Finding optimal customer clusters...")

    clustering_start = time.perf_counter()

    model, labels, scores = find_optimal_clusters(
        scaled_data,
        min_clusters=config["min_clusters"],
        max_clusters=config["max_clusters"],
        sample_size=config["silhouette_sample_size"],
        random_seed=config["random_seed"],
        batch_size=config["batch_size"],
        max_iter=config["max_iter"],
        n_init=config["n_init"]
    )

    clustering_time = time.perf_counter() - clustering_start

    customers["cluster"] = labels
    customers.to_csv(config["cluster_file"], index=False)
    scores.to_csv(config["silhouette_file"], index=False)

    plot_silhouette(scores, config["plot_file"])

    best_row = scores.loc[scores["silhouette_score"].idxmax()]

    cluster_summary = (
        customers.groupby("cluster")
        .agg(
            customer_count=("customer_id", "count"),
            average_bookings=("bookings_count", "mean"),
            average_spending=("average_spending", "mean"),
            average_recency=("recency_days", "mean")
        )
        .round(2)
    )

    cluster_summary.to_csv("results/cluster_summary.csv")

    total_time = time.perf_counter() - total_start

    performance = {
        "records_processed": len(customers),
        "generation_seconds": round(generation_time, 4),
        "preprocessing_seconds": round(preprocessing_time, 4),
        "clustering_seconds": round(clustering_time, 4),
        "total_execution_seconds": round(total_time, 4),
        "silhouette_sample_size": min(
            config["silhouette_sample_size"], len(customers)
        ),
        "optimal_cluster_count": int(best_row["clusters"]),
        "best_silhouette_score": round(
            float(best_row["silhouette_score"]), 4
        ),
        "cluster_sizes": {
            str(int(key)): int(value)
            for key, value in customers["cluster"].value_counts().items()
        }
    }

    with open(config["performance_file"], "w", encoding="utf-8") as file:
        json.dump(performance, file, indent=4)

    print("\nCUSTOMER SEGMENTATION COMPLETED")
    print("--------------------------------")
    print(f"Records processed: {len(customers):,}")
    print(f"Optimal clusters: {performance['optimal_cluster_count']}")
    print(f"Best silhouette score: {performance['best_silhouette_score']}")
    print(f"Total execution time: {total_time:.2f} seconds")

    print("\nSilhouette scores:")
    print(scores.to_string(index=False))

    print("\nCluster summary:")
    print(cluster_summary)

    print("\nGenerated files:")
    print(config["data_file"])
    print(config["cluster_file"])
    print(config["silhouette_file"])
    print(config["plot_file"])
    print(config["performance_file"])


if __name__ == "__main__":
    main()
