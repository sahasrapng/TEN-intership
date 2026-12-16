
"""Student Attendance Portal main application."""

import json
import time
from pathlib import Path

from data_processor import (
    BASE_DIR,
    load_settings,
    generate_attendance_data,
    validate_attendance_data,
    process_attendance
)

from scraper import scrape_public_tables, save_scraped_tables


def get_output_path(relative_path):
    """Ensure output paths stay inside the project directory."""

    path = (BASE_DIR / relative_path).resolve()

    if not path.is_relative_to(BASE_DIR.resolve()):
        raise ValueError("Output path escapes the project directory.")

    path.parent.mkdir(parents=True, exist_ok=True)

    return path


def main():
    """Run the complete attendance and scraping pipeline."""

    overall_start = time.perf_counter()

    print("=" * 55)
    print("       STUDENT ATTENDANCE PORTAL - LEVEL 21_1")
    print("=" * 55)

    try:
        settings = load_settings()

        # Generate attendance records.
        print("\nGenerating attendance dataset...")

        generation_start = time.perf_counter()

        attendance_data = generate_attendance_data(settings)

        generation_time = time.perf_counter() - generation_start

        validate_attendance_data(attendance_data)

        if len(attendance_data) != settings["target_records"]:
            raise ValueError("Incorrect attendance record count.")

        print(f"Generated records: {len(attendance_data):,}")
        print(f"Generation time: {generation_time:.4f} seconds")

        input_path = get_output_path(settings["input_file"])

        attendance_data.to_csv(
            input_path,
            index=False
        )

        # Process attendance.
        print("\nProcessing attendance...")

        clustered, report = process_attendance(
            attendance_data,
            settings
        )

        # Optional public portal scraping.
        scraping_start = time.perf_counter()

        if settings["scraping_enabled"]:

            print("\nScraping configured public portals...")

            if not settings["table_urls"]:
                raise ValueError(
                    "Scraping is enabled but no URLs are configured."
                )

            if not settings["allowed_domains"]:
                raise ValueError(
                    "Scraping is enabled but no domains are allowed."
                )

            scrape_result = scrape_public_tables(
                settings["table_urls"],
                settings["allowed_domains"],
                settings["request_timeout"],
                settings["max_response_bytes"],
                settings["max_tables_per_page"]
            )

            scraped_directory = get_output_path("data/scraped_tables")

            saved_files = save_scraped_tables(
                scrape_result,
                scraped_directory
            )

            print(f"Tables extracted: {scrape_result['total_tables']}")
            print(f"Scraped rows: {scrape_result['total_scraped_rows']:,}")

            for error in scrape_result["errors"]:
                print(
                    f"Scraping warning: {error['source_url']} - "
                    f"{error['error']}"
                )

            scrape_summary = {
                "scraping_enabled": True,
                "total_tables": scrape_result["total_tables"],
                "total_scraped_rows": scrape_result["total_scraped_rows"],
                "scraping_time_seconds": scrape_result["scraping_time_seconds"],
                "saved_files": saved_files,
                "errors": scrape_result["errors"]
            }

        else:
            print("\nExternal portal scraping is disabled.")

            scrape_summary = {
                "scraping_enabled": False,
                "total_tables": 0,
                "total_scraped_rows": 0,
                "scraping_time_seconds": 0,
                "saved_files": [],
                "errors": []
            }

        scraping_time = time.perf_counter() - scraping_start

        # Save attendance reports.
        print("\nSaving attendance reports...")

        clustered.to_csv(
            get_output_path(settings["student_report"]),
            index=False
        )

        clustered[
            [
                "student_id",
                "department",
                "attendance_percentage",
                "cluster"
            ]
        ].to_csv(
            get_output_path(settings["cluster_report"]),
            index=False
        )

        clustered[
            clustered["attendance_percentage"]
            < settings["attendance_threshold"]
        ].to_csv(
            get_output_path(settings["low_attendance_report"]),
            index=False
        )

        # Save performance details.
        overall_time = time.perf_counter() - overall_start

        report["generation_time_seconds"] = round(
            generation_time, 4
        )

        report["total_execution_time_seconds"] = round(
            overall_time, 4
        )

        report["records_per_second_overall"] = round(
            len(attendance_data) / overall_time,
            2
        ) if overall_time else 0

        report["scraping_time_seconds"] = round(
            scraping_time, 4
        )

        report["scraping_summary"] = scrape_summary

        with open(
            get_output_path(settings["analysis_report"]),
            "w",
            encoding="utf-8"
        ) as file:
            json.dump(report, file, indent=4)

        with open(
            get_output_path(settings["scraped_report"]),
            "w",
            encoding="utf-8"
        ) as file:
            json.dump(scrape_summary, file, indent=4)

        # Display final results.
        print("\n" + "=" * 55)
        print("                FINAL RESULTS")
        print("=" * 55)

        print(f"Total records: {report['total_records']:,}")
        print(f"Total students: {report['total_students']}")
        print(f"Average attendance: {report['average_attendance']}%")
        print(
            f"Low attendance students: "
            f"{report['low_attendance_students']}"
        )
        print(
            f"Satisfactory students: "
            f"{report['satisfactory_students']}"
        )

        print("\nPerformance:")
        print(f"Generation time: {generation_time:.4f} seconds")
        print(
            f"Attendance processing time: "
            f"{report['processing_time_seconds']:.4f} seconds"
        )
        print(f"Scraping time: {scraping_time:.4f} seconds")
        print(f"Total execution time: {overall_time:.4f} seconds")
        print(
            f"Overall throughput: "
            f"{report['records_per_second_overall']:,.2f} records/second"
        )

        print("\nStatistical analysis:")
        print(
            report["statistical_analysis"]["interpretation"]
        )

        print("\nAll reports generated successfully!")

    except (
        ValueError,
        TypeError,
        FileNotFoundError,
        OSError
    ) as error:

        print(f"\nApplication error: {error}")
        raise SystemExit(1) from error

    except Exception as error:

        print(f"\nUnexpected error: {error}")
        raise SystemExit(1) from error


if __name__ == "__main__":
    main()
