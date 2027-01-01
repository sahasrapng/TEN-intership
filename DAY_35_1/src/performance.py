import json
import time
from pathlib import Path


class PerformanceTracker:

    def start(self):
        self.start_time = time.perf_counter()

    def stop(self):
        return round(
            time.perf_counter() - self.start_time,
            4
        )


def save_performance(records, execution_time, output_path):

    path = Path(output_path)
    path.parent.mkdir(parents=True, exist_ok=True)

    report = {
        "record_count": records,
        "execution_time_seconds": execution_time
    }

    with path.open("w", encoding="utf-8") as file:
        json.dump(report, file, indent=4)

    return report
