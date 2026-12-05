
import time
from pathlib import Path
from scraper import extract_tables


def measure_execution_time(iterations=1000):

    sample_file = Path(__file__).parent / "tests" / "sample.html"
    html = sample_file.read_text(encoding="utf-8")

    # Warm-up
    extract_tables(html)

    start_time = time.perf_counter()

    for _ in range(iterations):
        extract_tables(html)

    end_time = time.perf_counter()

    total_time = end_time - start_time
    average_time = total_time / iterations

    print("\n--- Hospital Scraper Performance ---")
    print(f"Total executions: {iterations}")
    print(f"Total time: {total_time:.6f} seconds")
    print(f"Average time: {average_time:.8f} seconds")
    print("------------------------------------")

    return total_time, average_time


if __name__ == "__main__":
    measure_execution_time()
