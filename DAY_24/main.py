"""Run the complete Level 24 attendance segmentation pipeline."""

import json
import logging
import time

from pathlib import Path

import pandas as pd

from src.data_generator import generate_attendance_data

from src.data_processor import (
    validate_attendance_data,
    build_student_features
)

from src.clustering import (
    select_and_fit_clusters,
    FEATURE_COLUMNS
)

from src.visualization import (
    plot_silhouette_scores,
    plot_silhouette_details,
    plot_cluster_profiles
)


BASE_DIR = Path(__file__).resolve().parent

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(message)s"
)

LOGGER = logging.getLogger("attendance-segmentation")


def load_settings():

    settings_path = (
        BASE_DIR / "config" / "settings.json"
    )

    try:

        settings = json.loads(
            settings_path.read_text(
                encoding="utf-8"
            )
        )

    except (OSError, json.JSONDecodeError) as exc:

        raise RuntimeError(
            f"Unable to load settings: {exc}"
        ) from exc

    if int(settings.get("records", 0)) <= 0:
        raise ValueError(
            "Record count must be positive."
        )

    if (
        int(settings["students"])
        * int(settings["days"])
        != int(settings["records"])
    ):

        raise ValueError(
            "Records must equal students multiplied by days."
        )

    return settings


def run_pipeline():

    settings = load_settings()

    data_dir = BASE_DIR / settings["data_dir"]

    reports_dir = BASE_DIR / settings["output_dir"]

    data_dir.mkdir(
        parents=True,
        exist_ok=True
    )

    reports_dir.mkdir(
        parents=True,
        exist_ok=True
    )

    start = time.perf_counter()

    # STEP 1: Generate attendance records.

    LOGGER.info(
        "Generating %s attendance records",
        f'{settings["records"]:,}'
    )

    data = generate_attendance_data(
        students=settings["students"],
        days=settings["days"],
        random_state=settings["random_state"]
    )

    validate_attendance_data(
        data,
        expected_records=settings["records"]
    )

    data.to_csv(
        data_dir / settings["attendance_file"],
        index=False
    )

    generated_at = time.perf_counter()

    # STEP 2: Feature engineering.

    LOGGER.info(
        "Engineering student-level features"
    )

    features = build_student_features(data)

    # STEP 3: Clustering.

    LOGGER.info(
        "Evaluating optimal cluster count"
    )

    clustering = select_and_fit_clusters(
        features,
        min_clusters=settings["min_clusters"],
        max_clusters=settings["max_clusters"],
        random_state=settings["random_state"],
        n_init=settings["n_init"],
        max_iter=settings["max_iter"],
        silhouette_sample_size=settings[
            "silhouette_sample_size"
        ]
    )

    clustered_at = time.perf_counter()

    segmented = clustering["result"]

    # STEP 4: Save student segments.

    segmented.to_csv(
        reports_dir / settings["cluster_file"],
        index=False
    )

    # STEP 5: Generate visualizations.

    plot_silhouette_scores(
        clustering["scores"],
        reports_dir / settings["silhouette_plot"]
    )

    plot_silhouette_details(
        clustering["silhouette_values"],
        clustering["silhouette_labels"],
        reports_dir / settings["silhouette_detail_plot"]
    )

    plot_cluster_profiles(
        segmented,
        reports_dir / settings["profile_plot"]
    )

    # STEP 6: Calculate cluster sizes.

    counts = (
        segmented["cluster"]
        .value_counts()
        .sort_index()
        .to_dict()
    )

    profiles = (
        segmented.groupby("cluster")[FEATURE_COLUMNS]
        .mean()
        .round(4)
    )

    total_time = time.perf_counter() - start

    # STEP 7: Save metrics and execution timings.

    metrics = {

        "level": 24,

        "attendance_records": len(data),

        "students_segmented": len(segmented),

        "selected_cluster_count": clustering["best_k"],

        "cluster_sizes": {
            str(k): int(v)
            for k, v in counts.items()
        },

        "silhouette_scores": clustering["scores"],

        "selected_mean_silhouette": round(
            max(
                row["silhouette_score"]
                for row in clustering["scores"]
            ),
            6
        ),

        "timings_seconds": {

            "generation_and_validation": round(
                generated_at - start,
                4
            ),

            "feature_engineering_and_clustering": round(
                clustered_at - generated_at,
                4
            ),

            "plots_and_reports": round(
                time.perf_counter() - clustered_at,
                4
            ),

            "total": round(total_time, 4)
        },

        "cluster_profiles": profiles.to_dict(
            orient="index"
        ),

        "notes": [

            "Clustering is performed at student level.",

            "Present and Late count as attended.",

            "Leave is excluded from the attendance denominator.",

            "Silhouette scores help evaluate cluster separation."

        ]
    }

    metrics_path = (
        reports_dir / settings["metrics_file"]
    )

    metrics_path.write_text(
        json.dumps(metrics, indent=2),
        encoding="utf-8"
    )

    LOGGER.info(
        "Processed %s records",
        f"{len(data):,}"
    )

    LOGGER.info(
        "Segmented %s students into %s clusters",
        f"{len(segmented):,}",
        clustering["best_k"]
    )

    LOGGER.info(
        "Total execution time: %.2f seconds",
        total_time
    )

    LOGGER.info(
        "Reports saved to %s",
        reports_dir
    )

    return metrics


if __name__ == "__main__":

    try:

        run_pipeline()

    except (ValueError, RuntimeError, OSError) as exc:

        LOGGER.exception(
            "Pipeline failed: %s",
            exc
        )

        raise SystemExit(1) from exc
