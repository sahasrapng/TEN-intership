
import json
import time
from pathlib import Path

import duckdb


BASE_DIR = Path(__file__).resolve().parent


def run_queries():
    config_path = BASE_DIR / "config.json"
    sql_path = BASE_DIR / "queries.sql"

    if not config_path.exists():
        raise FileNotFoundError("config.json is missing")

    if not sql_path.exists():
        raise FileNotFoundError("queries.sql is missing")

    with open(config_path, "r") as file:
        config = json.load(file)

    database_path = BASE_DIR / config["database_file"]

    if not database_path.exists():
        raise FileNotFoundError(
            "Database not found. Run generate_data.py first."
        )

    sql_text = sql_path.read_text(encoding="utf-8")
    queries = [
        query.strip()
        for query in sql_text.split(";")
        if query.strip()
    ]

    connection = duckdb.connect(str(database_path), read_only=True)

    try:
        print("\nHOSPITAL SQL JOIN PERFORMANCE")
        print("=" * 45)

        for number, query in enumerate(queries, start=1):
            start_time = time.perf_counter()

            result_count = connection.execute(
                f"SELECT COUNT(*) FROM ({query}) AS query_result"
            ).fetchone()[0]

            elapsed = time.perf_counter() - start_time

            print(f"\nQuery {number}")
            print(f"Records returned: {result_count:,}")
            print(f"Execution time: {elapsed:.4f} seconds")

    finally:
        connection.close()


if __name__ == "__main__":
    try:
        run_queries()
    except Exception as error:
        print(f"Error: {error}")
        raise
