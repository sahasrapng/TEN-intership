
"""Generate attendance records and measure execution time."""

import json
import time
from pathlib import Path

from src.data_generator import load_settings, generate_and_save


def main():
    start = time.perf_counter()

    settings = load_settings()
    data = generate_and_save(settings)

    elapsed = time.perf_counter() - start

    report = {
        "records_processed": int(len(data)),
        "students": int(data["student_id"].nunique()),
        "generation_time_seconds": round(elapsed, 4),
        "output_file": settings["output_file"]
    }

    report_path = Path(settings["performance_file"])
    report_path.parent.mkdir(parents=True, exist_ok=True)

    with report_path.open("w", encoding="utf-8") as file:
        json.dump(report, file, indent=4)

    print("Attendance dataset generated successfully.")
    print(f"Records: {len(data):,}")
    print(f"Students: {data['student_id'].nunique():,}")
    print(f"Execution time: {elapsed:.4f} seconds")
    print(f"Saved to: {settings['output_file']}")
    print(f"Performance report: {settings['performance_file']}")


if __name__ == "__main__":
    main()
