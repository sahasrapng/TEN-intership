import json
import time
from pathlib import Path
from generate_data import generate_dataset
from model_analysis import compare_models
from security_audit import audit_project
BASE_DIR = Path(__file__).resolve().parent
def main():
    start_time = time.perf_counter()

    print("\n=== Hospital Appointment ML Project ===")

    print("\n1. Generating synthetic dataset...")
    data = generate_dataset()

    print("\n2. Comparing baseline and engineered models...")
    results = compare_models(data)

    print("\n3. Running security audit...")
    findings = audit_project(BASE_DIR)

    elapsed_time = time.perf_counter() - start_time

    results_folder = BASE_DIR / "results"
    results_folder.mkdir(exist_ok=True)

    summary = {
        "dataset_rows": len(data),
        "best_model": results.loc[
            results["r_squared"].idxmax(), "model"
        ],
        "best_r_squared": float(results["r_squared"].max()),
        "security_findings": len(findings),
        "total_runtime_seconds": round(elapsed_time, 4)
    }

    with (results_folder / "run_summary.json").open(
        "w", encoding="utf-8"
    ) as file:
        json.dump(summary, file, indent=4)

    print("\n=== Project Summary ===")
    for key, value in summary.items():
        print(f"{key}: {value}")

    print("\nProject completed.")


if __name__ == "__main__":
    main()
