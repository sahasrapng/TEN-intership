import sqlite3
import time
from database import get_connection
from generate_data import generate_dataset
from queries import QUERIES, execute_queries, explain_query
from config import REPORT_FILE, OUTPUT_DIR, ORDER_COUNT
def main():
    start = time.perf_counter()
    connection = None
    try:
        if sqlite3.sqlite_version_info < (3, 39, 0):
            raise RuntimeError(
                "SQLite 3.39 or later is required "
                "for RIGHT and FULL OUTER JOIN."
            )
        print("\nFOOD DELIVERY TRACKER")
        print("=" * 45)
        connection = get_connection()
        print("\nGenerating relational dataset...")
        counts = generate_dataset(connection)
        if counts["orders"] != ORDER_COUNT:
            raise ValueError("Incorrect order count.")
        print("\nTABLE RECORD COUNTS")
        for table, count in counts.items():
            print(f"{table}: {count:,}")
        print("\nEXECUTING SQL JOINS")
        results = execute_queries(connection)
        for name, result in results.items():
            print(f"\n{name.upper()}")
            print(f"Records: {result['records']:,}")
            print(
                f"Time: {result['execution_time']:.6f} seconds"
            )
        print("\nQUERY EXECUTION PLANS")
        for name, query in QUERIES.items():
            print(f"\n{name.upper()}")
            plan = explain_query(connection, query)
            for row in plan:
                print(row)
        OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
        total_time = time.perf_counter() - start
        with open(
            REPORT_FILE,"w",encoding="utf-8") as file:
            file.write("FOOD DELIVERY SQL PERFORMANCE REPORT\n")
            file.write("=" * 45 + "\n\n")
            file.write(f"Orders: {counts['orders']}\n")
            for name, result in results.items():
                file.write(
                    f"{name}: {result['records']} records, "
                    f"{result['execution_time']:.6f} seconds\n"
                )
            file.write(
                f"\nTotal execution time: {total_time:.6f} seconds\n"
            )
        print("\nPROJECT COMPLETED")
        print(f"Total execution time: {total_time:.4f} seconds")
        print(f"Report saved: {REPORT_FILE}")
    except (sqlite3.Error, ValueError, OSError, RuntimeError) as error:
        print(f"Application error: {error}")
        raise
    finally:
        if connection is not None:
            connection.close()
if __name__ == "__main__":
    main(
