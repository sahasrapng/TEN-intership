import json
import time
from pathlib import Path


class PerformanceTracker:

    def __init__(self):
        self.start_time = None

    def start(self):
        self.start_time = time.perf_counter()

    def stop(self):
        if self.start_time is None:
            raise RuntimeError("Performance tracker was not started")

        return round(
            time.perf_counter() - self.start_time,
            4
        )


def save_performance(
    record_count,
    execution_time,
    output_path
):
    path = Path(output_path)
    path.parent.mkdir(parents=True, exist_ok=True)

    report = {
        "record_count": record_count,
        "execution_time_seconds": execution_time
    }

    with path.open("w", encoding="utf-8") as file:
        json.dump(report, file, indent=4)

    return report
