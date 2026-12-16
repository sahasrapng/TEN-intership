"""Student Attendance Portal application."""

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


def get_output_path(relative_path):
    """Prevent output paths from escaping the project directory."""

    path = (BASE_DIR / relative_path).resolve()

    if not path.is_relative_to(BASE_DIR.resolve()):
        raise ValueError("Output path must remain inside the project.")

    path.parent.mkdir(parents=True, exist_ok=True)

    return path


def main():
    """Execute the Student Attendance Portal."""

    overall_start = time.perf_counter()

    print("=" * 55)
    print("          STUDENT ATTENDANCE PORTAL")
    print("=" * 55)

    try:
        settings = load_settings()

        print("\nGenerating attendance records...")

        generation_start = time.perf_counter()

        attendance_data = generate_attendance_data(settings)

        generation_time = time.perf_counter() - generation_start

        validate_attendance_data(attendance_data)

        print(f"Records generated: {len(attendance_data):,}")
        print(f"Generation time: {generation_time:.4f} seconds")

        if len(attendance_data) != settings["target_records"]:
            raise ValueError("Generated record count does not match target.")

        input_path = get_output_path(settings["input_file"])
        attendance_data.to_csv(input_path, index=False)

        print("\nProcessing attendance data...")

        clustered, report = process_attendance(
            attendance_data,
            settings
        )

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
        ) if overall_time > 0 else 0

        student_report = get_output_path(
            settings["student_report"]
        )

        cluster_report = get_output_path(
            settings["cluster_report"]
        )

        low_attendance_report = get_output_path(
            settings["low_attendance_report"]
        )

        analysis_report = get_output_path(
            settings["report_file"]
        )

        clustered.to_csv(student_report, index=False)

        clustered[
            ["student_id", "department", "attendance_percentage", "cluster"]
        ].to_csv(cluster_report, index=False)

        clustered[
            clustered["attendance_percentage"]
            < settings["attendance_threshold"]
        ].to_csv(low_attendance_report, index=False)

        with open(
            analysis_report,
            "w",
            encoding="utf-8"
        ) as file:
            json.dump(report, file, indent=4)

        print("\n" + "=" * 55)
        print("             ATTENDANCE RESULTS")
        print("=" * 55)

        print(f"Total records       : {report['total_records']:,}")
        print(f"Total students      : {report['total_students']:,}")
        print(f"Average attendance : {report['average_attendance']}%")
        print(
            f"Low attendance     : {report['low_attendance_students']}"
        )
        print(
            f"Satisfactory       : {report['satisfactory_students']}"
        )

        print("\nStatistical analysis:")
        print(
            report["statistical_analysis"]["interpretation"]
        )

        print("\nProcessing performance:")
        print(
            f"Processing time: {report['processing_time_seconds']:.4f} seconds"
        )
        print(
            f"Overall time: {overall_time:.4f} seconds"
        )
        print(
            f"Overall throughput: "
            f"{report['records_per_second_overall']:,.2f} records/second"
        )

        print("\nReports generated:")
        print(input_path)
        print(student_report)
        print(cluster_report)
        print(low_attendance_report)
        print(analysis_report)

        print("\nStudent Attendance Portal completed successfully!")

    except (ValueError, TypeError, FileNotFoundError, OSError) as error:
        print(f"\nApplication error: {error}")
        raise SystemExit(1) from error

    except Exception as error:
        print(f"\nUnexpected application error: {error}")
        raise SystemExit(1) from error


if __name__ == "__main__":
    main()
