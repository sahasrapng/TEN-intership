
import time
import re
from pathlib import Path
from scraper import extract_tables


def measure_execution_time(iterations=1000):

    if not isinstance(iterations, int) or iterations <= 0:
        raise ValueError("Iterations must be a positive integer")

    project_folder = Path(__file__).parent
    sample_file = project_folder / "tests" / "sample.html"
    readme_file = project_folder / "README.md"

    if not sample_file.exists():
        raise FileNotFoundError("Sample HTML file not found")

    if not readme_file.exists():
        raise FileNotFoundError("README.md not found")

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

    # Update README automatically
    readme = readme_file.read_text(encoding="utf-8")

    performance_section = f"""## Performance Measurement

- Total executions: {iterations}
- Total execution time: {total_time:.6f} seconds
- Average execution time: {average_time:.8f} seconds

Measured using Python time.perf_counter() on the sample hospital HTML.

Run `python benchmark.py` to update these measurements.
"""

    pattern = r"(?ms)^## Performance Measurement\s*$.*?(?=^## |\Z)"

    if not re.search(pattern, readme):
        raise ValueError("Performance Measurement section not found in README")

    updated_readme = re.sub(
        pattern,
        performance_section + "\n",
        readme,
        count=1
    )

    readme_file.write_text(updated_readme, encoding="utf-8")

    print("\nREADME updated with actual execution-time results!")

    return total_time, average_time


if __name__ == "__main__":
    measure_execution_time()
