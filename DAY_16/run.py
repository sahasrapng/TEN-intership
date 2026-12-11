import json
import time
from pathlib import Path
from data_generator import generate_customers
from clustering import run_clustering
BASE_DIR = Path(__file__).resolve().parent
def load_settings():
    settings_path = BASE_DIR / "config" / "settings.json"
    with settings_path.open("r", encoding="utf-8") as file:
        settings = json.load(file)
    required = [
        "record_count",
        "random_seed",
        "min_clusters",
        "max_clusters",
        "silhouette_sample_size",
        "data_directory",
        "report_directory",
        "plot_directory"
    ]
    for key in required:
        if key not in settings:
            raise ValueError(f"Missing configuration: {key}")

    if (
        not isinstance(settings["record_count"], int)
        or isinstance(settings["record_count"], bool)
        or settings["record_count"] < 10
    ):
        raise ValueError("record_count must be an integer >= 10.")

    for key in ["random_seed", "min_clusters", "max_clusters",
                "silhouette_sample_size"]:
        if not isinstance(settings[key], int):
            raise ValueError(f"{key} must be an integer.")

    if settings["min_clusters"] < 2:
        raise ValueError("min_clusters must be at least 2.")

    if settings["max_clusters"] < settings["min_clusters"]:
        raise ValueError("max_clusters must be >= min_clusters.")

    if settings["max_clusters"] >= settings["record_count"]:
        raise ValueError("max_clusters must be less than record_count.")

    if settings["silhouette_sample_size"] < 2:
        raise ValueError("silhouette_sample_size must be >= 2.")

    for key in ["data_directory", "report_directory", "plot_directory"]:
        path = Path(settings[key])

        if path.is_absolute() or ".." in path.parts:
            raise ValueError(f"Unsafe path in {key}.")

    return settings


def main():
    total_start = time.perf_counter()

    settings = load_settings()

    data_dir = BASE_DIR / settings["data_directory"]
    report_dir = BASE_DIR / settings["report_directory"]
    plot_dir = BASE_DIR / settings["plot_directory"]

    for directory in [data_dir, report_dir, plot_dir]:
        directory.mkdir(parents=True, exist_ok=True)

    generation_start = time.perf_counter()

    customers = generate_customers(
        settings["record_count"],
        settings["random_seed"]
    )

    generation_time = time.perf_counter() - generation_start

    clustering_start = time.perf_counter()

    clustered_data, report = run_clustering(
        customers,
        min_clusters=settings["min_clusters"],
        max_clusters=settings["max_clusters"],
        sample_size=settings["silhouette_sample_size"],
        seed=settings["random_seed"],
        plot_directory=plot_dir
    )

    clustering_time = time.perf_counter() - clustering_start

    csv_path = data_dir / "customer_segments.csv"
    clustered_data.to_csv(csv_path, index=False)

    total_time = time.perf_counter() - total_start

    report["project"] = "E-commerce Customer Segmentation"
    report["records_processed"] = len(clustered_data)
    report["execution_time_seconds"] = {
        "data_generation": round(generation_time, 4),
        "clustering_and_plots": round(clustering_time, 4),
        "total": round(total_time, 4)
    }

    report_path = report_dir / "clustering_report.json"

    with report_path.open("w", encoding="utf-8") as file:
        json.dump(report, file, indent=4)

    print("\nCUSTOMER SEGMENTATION COMPLETED")
    print("--------------------------------")
    print(f"Records processed: {len(clustered_data)}")
    print(f"Optimal clusters: {report['optimal_clusters']}")
    print(f"Silhouette scores: {report['silhouette_scores']}")
    print(f"Execution time: {total_time:.4f} seconds")
    print(f"CSV: {csv_path}")
    print(f"Report: {report_path}")
    print(f"Plots: {plot_dir}")


if __name__ == "__main__":
    try:
        main()
    except (ValueError, TypeError, OSError, KeyError) as error:
        print(f"Project failed: {error}")
        raise
