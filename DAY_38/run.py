import json
import time
from pathlib import Path

from data_generator import generate_dirty_movies
from data_cleaning import clean_movie_data, inspect_dirty_data
from analysis import compare_datasets


def load_settings():
    config_path = Path("config/settings.json")

    if not config_path.exists():
        raise FileNotFoundError("Configuration file not found")

    with config_path.open("r", encoding="utf-8") as file:
        settings = json.load(file)

    required = [
        "record_count",
        "random_seed",
        "missing_rate",
        "duplicate_rate",
        "output_directory",
        "report_directory",
        "fill_strategy"
    ]

    for key in required:
        if key not in settings:
            raise ValueError(f"Missing configuration setting: {key}")

    if not isinstance(settings["record_count"], int):
        raise ValueError("record_count must be an integer")

    if settings["record_count"] <= 0:
        raise ValueError("record_count must be positive")

    return settings


def main():
    total_start = time.perf_counter()
    settings = load_settings()

    data_dir = Path(settings["output_directory"])
    report_dir = Path(settings["report_directory"])

    data_dir.mkdir(parents=True, exist_ok=True)
    report_dir.mkdir(parents=True, exist_ok=True)

    # Generate dirty movie data.
    start = time.perf_counter()

    dirty_df = generate_dirty_movies(
        record_count=settings["record_count"],
        random_seed=settings["random_seed"],
        missing_rate=settings["missing_rate"],
        duplicate_rate=settings["duplicate_rate"]
    )

    generation_time = time.perf_counter() - start

    # Inspect dirty data.
    start = time.perf_counter()
    dirty_report = inspect_dirty_data(dirty_df)
    inspection_time = time.perf_counter() - start

    # Clean dataset.
    start = time.perf_counter()

    cleaned_df = clean_movie_data(
        dirty_df,
        fill_strategy=settings["fill_strategy"]
    )

    cleaning_time = time.perf_counter() - start

    # Analyze before and after cleaning.
    start = time.perf_counter()
    comparison = compare_datasets(dirty_df, cleaned_df)
    analysis_time = time.perf_counter() - start

    # Save datasets.
    dirty_df.to_csv(data_dir / "dirty_movies.csv", index=False)
    cleaned_df.to_csv(data_dir / "cleaned_movies.csv", index=False)

    total_time = time.perf_counter() - total_start

    report = {
        "configured_records": settings["record_count"],
        "actual_dirty_records": len(dirty_df),
        "cleaned_records": len(cleaned_df),
        "fill_strategy": settings["fill_strategy"],
        "dirty_data_inspection": dirty_report,
        "comparison": comparison,
        "timings_seconds": {
            "generation": round(generation_time, 4),
            "inspection": round(inspection_time, 4),
            "cleaning": round(cleaning_time, 4),
            "analysis": round(analysis_time, 4),
            "total": round(total_time, 4)
        }
    }

    report_path = report_dir / "cleaning_report.json"

    with report_path.open("w", encoding="utf-8") as file:
        json.dump(report, file, indent=4)

    print("Movie Recommendation App - Level 38")
    print("-----------------------------------")
    print(f"Configured records: {settings['record_count']:,}")
    print(f"Generated records: {len(dirty_df):,}")
    print(f"Cleaned records: {len(cleaned_df):,}")
    print(f"Missing values before: {dirty_df.isna().sum().sum():,}")
    print(f"Missing values after: {cleaned_df.isna().sum().sum():,}")
    print(f"Total execution time: {total_time:.4f} seconds")
    print(f"Report saved: {report_path}")


if __name__ == "__main__":
    main()
