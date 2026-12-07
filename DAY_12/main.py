import json
import time
from pathlib import Path
import pandas as pd
from generate_data import generate_dataset, load_config
from preprocessing import preprocess_data
from clustering import evaluate_clusters
from silhouette_analysis import (
    create_silhouette_plot,
    create_score_plot
)
from security_audit import audit_project
BASE_DIR = Path(__file__).resolve().parent
def main():
    start = time.perf_counter()
    config = load_config()
    output = BASE_DIR / config["output_folder"]
    output.mkdir(parents=True, exist_ok=True)
    print("1. Generating appointment data...")
    data = generate_dataset()
    data.to_csv(output / "appointments.csv", index=False)
    print("2. Preprocessing data...")
    scaled, scaler = preprocess_data(data)
    print("3. Evaluating cluster counts...")
    results, models = evaluate_clusters(
        scaled,
        min_clusters=config["min_clusters"],
        max_clusters=config["max_clusters"],
        seed=config["random_seed"]
    )

    results.to_csv(output / "silhouette_scores.csv", index=False)

    best_k = int(
        results.loc[results["silhouette_score"].idxmax(), "clusters"]
    )

    best_model = models[best_k]
    data["cluster"] = best_model.labels_
    data.to_csv(output / "patient_segments.csv", index=False)

    print(f"4. Best cluster count: {best_k}")

    create_score_plot(
        results,
        output / "cluster_score_comparison.png"
    )

    create_silhouette_plot(
        scaled,
        best_model.labels_,
        best_k,
        output / "best_silhouette_plot.png"
    )

    print("5. Running security audit...")
    findings = audit_project(BASE_DIR)

    elapsed = time.perf_counter() - start

    summary = {
        "dataset_size": len(data),
        "best_cluster_count": best_k,
        "best_silhouette_score": float(
            results["silhouette_score"].max()
        ),
        "security_findings": len(findings),
        "runtime_seconds": round(elapsed, 4)
    }

    with (output / "run_summary.json").open(
        "w", encoding="utf-8"
    ) as file:
        json.dump(summary, file, indent=4)

    print("\nProject Summary")
    print(json.dumps(summary, indent=4))
    print("\nProject completed successfully.")


if __name__ == "__main__":
    main()
