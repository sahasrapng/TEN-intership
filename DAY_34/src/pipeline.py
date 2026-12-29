
import json
import time
import tracemalloc
from pathlib import Path

from src.data_generator import generate_bookings
from src.data_cleaner import clean_bookings, detect_outliers
from src.statistics import calculate_statistics, dataset_quality


def run_pipeline(config):
    required = [
        "record_count",
        "random_seed",
        "missing_value_percentage",
        "duplicate_percentage",
        "outlier_percentage",
        "fill_strategy",
        "output_file",
        "dirty_file",
        "performance_file",
        "statistics_file"
    ]

    for key in required:
        if key not in config:
            raise ValueError(f"Missing configuration: {key}")

    if config["record_count"] <= 0:
        raise ValueError("Record count must be positive")

    if config["fill_strategy"] not in ("both", "ffill", "bfill"):
        raise ValueError("Invalid fill strategy")

    for key in [
        "missing_value_percentage",
        "duplicate_percentage",
        "outlier_percentage"
    ]:
        if not 0 <= config[key] <= 100:
            raise ValueError(f"Invalid percentage: {key}")

    output = Path(config["output_file"])
    dirty_output = Path(config["dirty_file"])
    performance_output = Path(config["performance_file"])
    statistics_output = Path(config["statistics_file"])

    for path in [
        output, dirty_output,
        performance_output, statistics_output
    ]:
        path.parent.mkdir(parents=True, exist_ok=True)

    tracemalloc.start()
    start = time.perf_counter()

    # Generate dirty dataset
    dirty_df = generate_bookings(config)

    dirty_quality = dataset_quality(dirty_df)
    dirty_outliers = detect_outliers(dirty_df)

    dirty_df.to_csv(dirty_output, index=False)

    # Clean dataset
    cleaned_df = clean_bookings(
        dirty_df,
        config["fill_strategy"]
    )

    cleaned_quality = dataset_quality(cleaned_df)
    cleaned_outliers = detect_outliers(cleaned_df)

    # Calculate statistical measures
    statistics = {
        "before_cleaning": calculate_statistics(dirty_df),
        "after_cleaning": calculate_statistics(cleaned_df),
        "outliers_before": dirty_outliers,
        "outliers_after": cleaned_outliers,
        "quality_before": dirty_quality,
        "quality_after": cleaned_quality
    }

    cleaned_df.to_csv(output, index=False)

    with open(statistics_output, "w") as file:
        json.dump(statistics, file, indent=4)

    elapsed = time.perf_counter() - start
    current_memory, peak_memory = tracemalloc.get_traced_memory()
    tracemalloc.stop()

    performance = {
        "records_generated": len(dirty_df),
        "records_after_cleaning": len(cleaned_df),
        "execution_time_seconds": round(elapsed, 4),
        "current_memory_mb": round(current_memory / 1024**2, 2),
        "peak_memory_mb": round(peak_memory / 1024**2, 2),
        "fill_strategy": config["fill_strategy"]
    }

    with open(performance_output, "w") as file:
        json.dump(performance, file, indent=4)

    print("\nEVENT TICKET BOOKING PIPELINE")
    print("--------------------------------")
    print("Generated records:", len(dirty_df))
    print("Cleaned records:", len(cleaned_df))
    print("Missing before:", dirty_quality["missing_values"])
    print("Missing after:", cleaned_quality["missing_values"])
    print("Duplicates before:", dirty_quality["duplicate_booking_ids"])
    print("Duplicates after:", cleaned_quality["duplicate_booking_ids"])
    print("Execution time:", round(elapsed, 4), "seconds")
    print("Peak memory:", round(peak_memory / 1024**2, 2), "MB")
    print("Output:", output)
    print("Statistics:", statistics_output)
    print("Performance:", performance_output)

    return performance
