
import argparse
import json
import sqlite3
import sys
import time
from pathlib import Path

from src.sql_database import create_database
from src.benchmark import execute_join_benchmarks


def main():
    parser = argparse.ArgumentParser(
        description="Event Ticket Booking SQL Join Benchmark"
    )

    parser.add_argument(
        "--config",
        default="config.json"
    )

    args = parser.parse_args()

    try:
        with open(args.config, "r", encoding="utf-8") as file:
            config = json.load(file)

        start = time.perf_counter()

        database_info = create_database(config)

        connection = sqlite3.connect(config["database_file"])

        try:
            version = sqlite3.sqlite_version_info

            if version < (3, 39, 0):
                raise RuntimeError(
                    "SQLite 3.39.0 or newer is required"
                )

            join_results = execute_join_benchmarks(connection)

        finally:
            connection.close()

        total_time = time.perf_counter() - start

        performance = {
            "records_requested": config["record_count"],
            "database_info": database_info,
            "sqlite_version": sqlite3.sqlite_version,
            "join_performance": join_results,
            "total_execution_time_seconds": round(total_time, 4)
        }

        performance_path = Path(config["performance_file"])
        results_path = Path(config["results_file"])

        performance_path.parent.mkdir(
            parents=True, exist_ok=True
        )
        results_path.parent.mkdir(
            parents=True, exist_ok=True
        )

        with open(performance_path, "w", encoding="utf-8") as file:
            json.dump(performance, file, indent=4)

        with open(results_path, "w", encoding="utf-8") as file:
            json.dump(join_results, file, indent=4)

        print("\nEVENT TICKET BOOKING – SQL BENCHMARK")
        print("=" * 45)

        print("Bookings:", database_info["bookings"])
        print("Customers:", database_info["customers"])
        print("Events:", database_info["events"])
        print("Payments:", database_info["payments"])

        for name, result in join_results.items():
            print(f"\n{name.upper()}")
            print("Rows:", result["rows_returned"])
            print("Time:", result["execution_time_seconds"], "seconds")

        print("\nTotal execution time:", round(total_time, 4), "seconds")
        print("Performance report:", performance_path)
        print("Join results:", results_path)

    except (OSError, ValueError, json.JSONDecodeError,
            sqlite3.Error, RuntimeError, TypeError) as error:
        print(f"Execution failed: {error}", file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()
