
"""Performance measurement utilities."""

import json
import time
from pathlib import Path


def save_performance_report(metrics, path):

    target = Path(path)
    target.parent.mkdir(parents=True, exist_ok=True)

    target.write_text(
        json.dumps(metrics, indent=2),
        encoding="utf-8"
    )


def dataframe_memory_mb(df):

    return round(
        df.memory_usage(deep=True).sum() / (1024 ** 2),
        3
    )


class Timer:

    def __enter__(self):
        self.started = time.perf_counter()
        return self

    def __exit__(self, exc_type, exc, tb):
        self.elapsed = round(
            time.perf_counter() - self.started,
            4
        )
