
"""Student Attendance Portal - SQL Joins Level 22."""

import argparse
import json
import time
from pathlib import Path

from src.database import get_connection, create_tables
from src.data_generator import generate_data
from src.queries import (
    run_all_joins,
    get_table_counts,
    explain_query
)


def load_config():
    """Load external project configuration."""

    path = Path("config.json")

    if not path.exists():
        raise FileNotFoundError("config.json not found.")

    with open(path, "r", encoding="utf-8") as file:
        return json.load(file)


def validate_config(config):
    """Validate required configuration values."""

    required = [
        "database_path",
        "students_count",
        "courses_count",
        "attendance_records",
        "large_scale_records",
        "batch_size",
        "random_seed",
        "report_path"
    ]

    for key in required:
        if key not in config:
            raise ValueError(f"Missing configuration: {key}")

    for key in [
        "students_count",
        "courses_count",
        "attendance_records",
        "large_scale_records",
        "batch_size"
    ]:
        if not isinstance(config[key], int) or config[key] <= 0:
            raise ValueError(f"{key} must be a positive integer.")


def save_report(report, report_path):
    """Save SQL performance results."""

    path = Path(report_path)
    path.parent.mkdir(parents=True, exist_ok=True)

    with open(path, "w", encoding="utf-8") as file:
        json.dump(report, file, indent=4)


def main():
    """Run the complete SQL joins pipeline."""

    parser = argparse.ArgumentParser()

    parser.add_argument(
        "--large-scale",
        action="store_true",
        help="Generate two million attendance records."
    )

    args = parser.parse_args()

    total_start = time.perf_counter()

    config = load_config()
    validate_config(config)

    record_count = (
        config["large_scale_records"]
        if args.large_scale
        else config["attendance_records"]
    )

    connection = None

    try:
        print("=" * 60)
        print("STUDENT ATTENDANCE PORTAL - SQL JOINS LEVEL 22")
        print("=" * 60)

        print("\nCreating database...")

        connection = get_connection(config["database_path"])

        create_tables(connection)

        print("\nGenerating relational datasets...")

        generation_start = time.perf_counter()

        table_counts_generated = generate_data(
            connection,
            config,
            record_count
        )

        generation_time = time.perf_counter() - generation_start

        print("\nTable generation completed.")

        for table, count in table_counts_generated.items():
            print(f"{table}: {count:,}")

        print("\nExecuting SQL JOIN queries...")

        query_start = time.perf_counter()

        join_results = run_all_joins(connection)

        query_time = time.perf_counter() - query_start

        print("\nJOIN RESULTS")
        print("-" * 60)

        for name, result in join_results.items():
            print(f"\n{name.upper()}")
            print(
                f"Records returned: "
                f"{result['records_returned']:,}"
            )
            print(
                f"Execution time: "
                f"{result['execution_time_seconds']:.4f} seconds"
            )
            print(
                f"Records per second: "
                f"{result['records_per_second']:,.2f}"
            )

        table_counts = get_table_counts(connection)

        query_plan = explain_query(
            connection,
            "inner_join"
        )

        total_time = time.perf_counter() - total_start

        report = {
            "project": "Student Attendance Portal",
            "level": 22,
            "database": "SQLite",
            "sqlite_version": __import__("sqlite3").sqlite_version,
            "target_attendance_records": record_count,
            "table_counts": table_counts,
            "generation_time_seconds": round(
                generation_time, 4
            ),
            "all_joins_time_seconds": round(
                query_time, 4
            ),
            "total_execution_time_seconds": round(
                total_time, 4
            ),
            "join_results": join_results,
            "inner_join_query_plan": [
                str(row) for row in query_plan
            ]
        }

        save_report(report, config["report_path"])

        print("\nTABLE VALIDATION")
        print("-" * 60)

        for table, count in table_counts.items():
            print(f"{table}: {count:,} records")

        print("\nPERFORMANCE SUMMARY")
        print("-" * 60)

        print(f"Generation time: {generation_time:.4f} seconds")
        print(f"All joins time: {query_time:.4f} seconds")
        print(f"Total time: {total_time:.4f} seconds")

        print(f"\nReport saved: {config['report_path']}")

        print("\nLEVEL 22 COMPLETED SUCCESSFULLY!")

    finally:
        if connection is not None:
            connection.close()


if __name__ == "__main__":
    main()
