import json
import sqlite3
import time

from config import BASE_DIR, load_settings
from database import (
    create_database,
    populate_database,
    execute_join_queries,
    get_table_counts
)


def main():
    start = time.perf_counter()

    settings = load_settings()

    database_path = BASE_DIR / settings["database_file"]
    report_path = BASE_DIR / settings["report_file"]

    database_path.parent.mkdir(parents=True, exist_ok=True)
    report_path.parent.mkdir(parents=True, exist_ok=True)

    connection = sqlite3.connect(database_path)

    try:
        create_database(connection)

        populate_database(
            connection,
            settings["record_count"],
            settings["batch_size"],
            settings["random_seed"]
        )

        table_counts = get_table_counts(connection)
        join_results = execute_join_queries(connection)

        total_time = time.perf_counter() - start

        report = {
            "configured_product_records": settings["record_count"],
            "table_counts": table_counts,
            "join_results": join_results,
            "total_execution_time_seconds": round(total_time, 4)
        }

        with open(report_path, "w", encoding="utf-8") as file:
            json.dump(report, file, indent=4)

        print("\nDAY 14_1 - SQL JOIN PERFORMANCE")
        print("--------------------------------")

        for table, count in table_counts.items():
            print(f"{table}: {count} records")

        for join, result in join_results.items():
            print(
                f"{join}: {result['rows_returned']} rows | "
                f"{result['execution_time_seconds']} seconds"
            )

        print(f"\nTotal execution time: {total_time:.4f} seconds")
        print(f"Performance report: {report_path}")

    finally:
        connection.close()


if __name__ == "__main__":
    try:
        main()
    except (ValueError, OSError, sqlite3.Error) as error:
        print(f"Database error: {error}")
        raise SystemExit(1)
