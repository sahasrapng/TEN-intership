import json
import time
from pathlib import Path
from config import load_config, BASE_DIR
from data_generator import generate_products
from catalogue_analysis import run_analysis

def main():
    start = time.perf_counter()
    settings = load_config()
    data_dir = BASE_DIR / settings["data_directory"]
    output_dir = BASE_DIR / settings["output_directory"]
    data_dir.mkdir(parents=True, exist_ok=True)
    output_dir.mkdir(parents=True, exist_ok=True)
    df = generate_products(
        settings["record_count"],
        settings["random_seed"]
    )
    df.to_csv(data_dir / "products.csv", index=False)
    result = run_analysis(
        df,
        output_dir,
        settings["significance_level"]
    )
    elapsed = time.perf_counter() - start
    result["execution_time_seconds"] = round(elapsed, 4)
    report_path = output_dir / "analysis_report.json"
    with report_path.open("w", encoding="utf-8") as file:
        json.dump(result, file, indent=4, allow_nan=False)
    print("\nE-COMMERCE ANALYSIS COMPLETED")
    print("--------------------------------")
    print(f"Records processed: {len(df)}")
    print(f"Execution time: {elapsed:.4f} seconds")
    print(f"Report: {report_path}")
    print(f"Charts: {output_dir}")
if __name__ == "__main__":
    try:
        main()
    except (ValueError, TypeError, FileNotFoundError) as error:
        print(f"Error: {error}")
        raise SystemExit(1)
    except Exception as error:
        print(f"Unexpected error: {error}")
        raise SystemExit(1)
