import json
from pathlib import Path

from src.pipeline import run_pipeline, validate_settings


def load_config():
    config_path = Path("config/settings.json")

    if not config_path.exists():
        raise FileNotFoundError("config/settings.json not found")

    with config_path.open("r", encoding="utf-8") as file:
        settings = json.load(file)

    validate_settings(settings)
    return settings


def main():
    settings = load_config()
    report = run_pipeline(settings)

    print("\nMovie Recommendation App – Level 38")
    print("-----------------------------------")
    print(
        "Configured movies:",
        f"{report['configured_movie_records']:,}"
    )

    print("\nDatabase table counts:")

    for table, count in report["table_record_counts"].items():
        print(f"{table}: {count:,}")

    print("\nSQL query results:")

    for query, result in report["query_results"].items():
        print(f"{query}: {result['rows_returned']:,} rows")

    print("\nExecution timings:")

    for task, seconds in report["timings_seconds"].items():
        print(f"{task}: {seconds:.4f} seconds")

    print("\nDatabase integrity:", report["database_integrity"])
    print("Report: reports/performance.json")


if __name__ == "__main__":
    main()
