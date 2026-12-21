import json
import sqlite3
import time
from pathlib import Path

from src.data_generator import (
    generate_accounts,
    generate_transactions,
    generate_unmatched_transactions
)
from src.database import (
    connect_database,
    create_tables,
    insert_dataframe
)
from src.sql_queries import run_all_joins


BASE_DIR = Path(__file__).resolve().parent


def main():
    with (BASE_DIR / "config.json").open(
        "r", encoding="utf-8"
    ) as file:
        config = json.load(file)

    records = config["records"]
    account_count = config["account_count"]
    batch_size = config["batch_size"]

    if not isinstance(records, int) or isinstance(records, bool) or records < 1:
        raise ValueError("records must be a positive integer")

    if not isinstance(account_count, int) or isinstance(account_count, bool) or account_count < 1:
        raise ValueError("account_count must be a positive integer")

    if not isinstance(batch_size, int) or isinstance(batch_size, bool) or batch_size < 1:
        raise ValueError("batch_size must be a positive integer")

    database_path = BASE_DIR / config["database_file"]
    report_path = BASE_DIR / config["report_file"]

    database_path.parent.mkdir(parents=True, exist_ok=True)
    report_path.parent.mkdir(parents=True, exist_ok=True)

    # Start with a fresh database for reproducible benchmarking.
    if database_path.exists():
        database_path.unlink()

    connection = connect_database(database_path)

    try:
        print("\nPERSONAL FINANCE TRACKER - LEVEL 26")
        print("=" * 55)

        pipeline_start = time.perf_counter()

        create_tables(connection)

        print(f"\nGenerating {account_count:,} accounts...")
        accounts = generate_accounts(
            account_count,
            config["random_seed"]
        )

        print(f"Generating {records:,} transactions...")
        transactions = generate_transactions(
            records,
            account_count,
            config["random_seed"]
        )

        # Insert records in batches.
        insert_dataframe(
            connection,
            accounts,
            "accounts",
            batch_size
        )

        insert_dataframe(
            connection,
            transactions,
            "transactions",
            batch_size
        )

        # Add unmatched records to demonstrate FULL OUTER JOIN.
        unmatched = generate_unmatched_transactions()

        insert_dataframe(
            connection,
            unmatched,
            "transactions",
            batch_size
        )

        print("\nDatabase created successfully.")

        print("\nRunning structured SQL joins...")
        join_start = time.perf_counter()

        results = run_all_joins(connection)

        join_elapsed = time.perf_counter() - join_start

        print("\nJOIN RESULTS")
        print("-" * 55)

        for name, dataframe in results.items():
            print(f"{name}: {len(dataframe):,} rows")

        print("\nSample account summary:")
        print(results["account_summary"].head(10).to_string(index=False))

        total_elapsed = time.perf_counter() - pipeline_start

        report = {
            "transaction_records_requested": records,
            "transaction_records_inserted": int(
                connection.execute(
                    "SELECT COUNT(*) FROM transactions"
                ).fetchone()[0]
            ),
            "account_records_inserted": int(
                connection.execute(
                    "SELECT COUNT(*) FROM accounts"
                ).fetchone()[0]
            ),
            "join_output_rows": {
                name: int(len(dataframe))
                for name, dataframe in results.items()
            },
            "join_execution_time_seconds": round(join_elapsed, 4),
            "total_pipeline_time_seconds": round(total_elapsed, 4),
            "transaction_records_per_second": round(
                records / total_elapsed, 2
            ) if total_elapsed > 0 else None,
            "sqlite_version": sqlite3.sqlite_version,
            "database_size_bytes": database_path.stat().st_size
        }

        with report_path.open("w", encoding="utf-8") as file:
            json.dump(report, file, indent=4)

        print("\nPERFORMANCE")
        print("-" * 55)
        print(f"Requested transactions: {records:,}")
        print(f"Actual transactions: {report['transaction_records_inserted']:,}")
        print(f"Join execution time: {join_elapsed:.4f} seconds")
        print(f"Total pipeline time: {total_elapsed:.4f} seconds")
        print(
            "Throughput:",
            f"{report['transaction_records_per_second']:,.2f} records/second"
        )
        print(f"Database: {database_path}")
        print(f"Report: {report_path}")

    finally:
        connection.close()


if __name__ == "__main__":
    main()
