from src.pipeline import run_pipeline


def main():
    try:
        jobs, report = run_pipeline()

        print("\nJOB BOARD PLATFORM - LEVEL 29")
        print("-" * 40)

        print(f"Total records: {report['total_records']}")
        print(
            f"Processing time: "
            f"{report['processing_time_seconds']} seconds"
        )
        print(
            f"Records per second: "
            f"{report['records_per_second']}"
        )
        print(
            f"Memory usage: "
            f"{report['memory_usage_mb']} MB"
        )
        print(
            f"Salary outliers: "
            f"{report['salary_outliers']}"
        )

        print("\nProcessing completed successfully.")

    except (ValueError, TypeError, FileNotFoundError,
            OSError, KeyError) as error:
        print(f"Execution failed: {error}")
        raise


if __name__ == "__main__":
    main()
