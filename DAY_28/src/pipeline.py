
import json
import time

from pathlib import Path

from src.data_generator import generate_customers
from src.segmentation import (
    segment_customers,
    save_silhouette_plot
)


def run_pipeline(config_path="config.json"):

    config_file = Path(config_path)

    if not config_file.is_file():
        raise FileNotFoundError("Configuration file not found")

    config = json.loads(
        config_file.read_text(encoding="utf-8")
    )

    records = int(config.get("records", 80000))

    output_dir = Path(config.get("output_dir", "reports"))
    data_dir = Path(config.get("data_dir", "data"))

    output_dir.mkdir(parents=True, exist_ok=True)
    data_dir.mkdir(parents=True, exist_ok=True)

    start = time.perf_counter()

    customers = generate_customers(
        records,
        int(config.get("random_state", 42))
    )

    segmented, scores, optimal_k = segment_customers(
        customers,
        min_clusters=int(config.get("min_clusters", 2)),
        max_clusters=int(config.get("max_clusters", 8)),
        sample_size=int(config.get("silhouette_sample_size", 4000)),
        random_state=int(config.get("random_state", 42)),
        batch_size=int(config.get("batch_size", 2048)),
        max_iter=int(config.get("max_iter", 100))
    )

    segmented.to_csv(
        output_dir / "customer_segments.csv",
        index=False
    )

    save_silhouette_plot(
        scores,
        str(output_dir / "silhouette_analysis.png")
    )

    elapsed = time.perf_counter() - start

    metrics = {
        "records": len(segmented),
        "optimal_k": optimal_k,
        "best_silhouette": scores[optimal_k],
        "silhouette_scores": scores,
        "runtime_seconds": round(elapsed, 4),
        "runtime_note": "Measured on the machine running this pipeline."
    }

    (output_dir / "runtime_metrics.json").write_text(
        json.dumps(metrics, indent=2),
        encoding="utf-8"
    )

    return {
        **metrics,
        "output_dir": str(output_dir)
    }
