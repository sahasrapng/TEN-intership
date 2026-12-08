import json
import time
from pathlib import Path
import pandas as pd
from config import load_settings, BASE_DIR
from data_generator import generate_catalogue
from catalogue import analyze_catalogue
def main():
    start = time.perf_counter()

    settings = load_settings()

    input_path = BASE_DIR / settings["input_file"]
    output_path = BASE_DIR / settings["output_file"]
    report_path = BASE_DIR / settings["report_file"]
    performance_path = BASE_DIR / settings["performance_file"]

    if not input_path.exists():
        generate_catalogue(
            record_count=settings["record_count"],
            output_path=str(input_path),
            seed=settings["random_seed"]
        )

    data = pd.read_csv(input_path)

    processed, category_summary, summary = analyze_catalogue(
        data,
        cluster_count=settings["cluster_count"]
    )

    output_path.parent.mkdir(parents=True, exist_ok=True)
    report_path.parent.mkdir(parents=True, exist_ok=True)

    processed.to_csv(output_path, index=False)

    category_summary.to_csv(
        BASE_DIR / "reports" / "category_summary.csv",
        index=False
    )

    elapsed = time.perf_counter() - start

    performance = {
        "records_processed": len(processed),
        "execution_time_seconds": round(elapsed, 4)
    }

    with open(report_path, "w", encoding="utf-8") as file:
        json.dump(summary, file, indent=4)

    with open(performance_path, "w", encoding="utf-8") as file:
        json.dump(performance, file, indent=4)

    print("\nECOMMERCE PRODUCT CATALOGUE ANALYSIS")
    print("-----------------------------------")
    print(f"Products processed: {len(processed)}")
    print(f"Average price: {summary['average_price']:.2f}")
    print(f"Average rating: {summary['average_rating']:.2f}")
    print(f"Product clusters: {summary['cluster_count']}")
    print(f"Execution time: {elapsed:.4f} seconds")
    print("\nAnalysis completed successfully.")


if __name__ == "__main__":
    try:
        main()
    except (ValueError, OSError, KeyError, pd.errors.ParserError) as error:
        print(f"Application error: {error}")
        raise SystemExit(1)
