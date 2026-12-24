from src.pipeline import run_pipeline


def main():
    try:
        jobs, report = run_pipeline()

        print("\nJOB BOARD PLATFORM - LEVEL 29_1")
        print("=" * 45)

        print(f"Records processed: {report['records_processed']:,}")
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

        print("\nStatistical Analysis:")
        for column, values in report["statistical_analysis"].items():
            print(f"{column}: {values}")

        print("\nScraping completed successfully.")

    except (ValueError, FileNotFoundError, OSError,
            KeyError, TypeError) as error:
        print(f"Pipeline failed: {error}")
        raise


if __name__ == "__main__":
    main()
