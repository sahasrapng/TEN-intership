
"""Measure pipeline performance."""

import json
import time
from pathlib import Path


class PerformanceTracker:
    def __init__(self):
        self.timings = {}
        self.start_time = time.perf_counter()

    def record(self, name, start):
        self.timings[name] = round(
            time.perf_counter() - start, 4
        )

    def finish(self, records, memory_mb):
        self.timings["total_seconds"] = round(
            time.perf_counter() - self.start_time, 4
        )

        self.timings["records_processed"] = int(records)
        self.timings["dataframe_memory_mb"] = round(
            float(memory_mb), 3
        )

        return self.timings

    def save(self, output_path):
        path = Path(output_path)
        path.parent.mkdir(parents=True, exist_ok=True)

        with path.open("w", encoding="utf-8") as file:
            json.dump(self.timings, file, indent=4)
