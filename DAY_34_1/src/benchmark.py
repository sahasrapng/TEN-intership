
import sqlite3
import time

from src.sql_queries import JOIN_QUERIES


def execute_join_benchmarks(connection):
    results = {}

    for name, query in JOIN_QUERIES.items():
        start = time.perf_counter()

        cursor = connection.execute(query)

        row_count = 0

        for _ in cursor:
            row_count += 1

        elapsed = time.perf_counter() - start

        results[name] = {
            "rows_returned": row_count,
            "execution_time_seconds": round(elapsed, 6)
        }

    return results
