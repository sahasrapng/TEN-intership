
import time
from pathlib import Path

import pandas as pd

from data_cleaner import clean_dataset, load_dataset, BASE_DIR, config


def benchmark(iterations=None):
    if iterations is None:
        iterations = config["benchmark_iterations"]

    if not isinstance(iterations, int) or iterations <= 0:
        raise ValueError("Iterations must be a positive integer")

    input_path = BASE_DIR / config["input_file"]
    df = load_dataset(input_path)

    start = time.perf_counter()

    for _ in range(iterations):
        clean_dataset(df, config["fill_method"])

    elapsed = time.perf_counter() - start

    average = elapsed / iterations

    print("\n--- BENCHMARK RESULTS ---")
    print(f"Total runs: {iterations}")
    print(f"Total time: {elapsed:.6f} seconds")
    print(f"Average time: {average:.6f} seconds")

    return average


if __name__ == "__main__":
    benchmark()
