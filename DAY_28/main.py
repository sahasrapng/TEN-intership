
from src.pipeline import run_pipeline


if __name__ == "__main__":

    result = run_pipeline()

    print("\nPERSONAL FINANCE TRACKER - LEVEL 28")

    print(f"Records: {result['records']:,}")

    print(f"Optimal clusters: {result['optimal_k']}")

    print(
        f"Silhouette score: "
        f"{result['best_silhouette']:.4f}"
    )

    print(
        f"Execution time: "
        f"{result['runtime_seconds']:.2f} seconds"
    )

    print(f"Outputs: {result['output_dir']}")
