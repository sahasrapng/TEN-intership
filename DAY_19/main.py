import json
import time
from pathlib import Path
import pandas as pd
from generate_data import generate_data, save_data
from analysis import run_analysis, save_report
BASE_DIR = Path(__file__).resolve().parent
def load_config():
    config_path = BASE_DIR / "config.json"
    if not config_path.exists():
        raise FileNotFoundError("config.json not found.")
    with config_path.open("r", encoding="utf-8") as file:
        config = json.load(file)
    count = config.get("record_count")
    significance = config.get("significance_level")
    if not isinstance(count, int) or isinstance(count, bool) or count <= 0:
        raise ValueError("record_count must be a positive integer.")
    if (
        not isinstance(significance, (int, float))
        or isinstance(significance, bool)
        or not 0 < significance < 1
    ):
        raise ValueError("significance_level must be between 0 and 1.")
    return config
def main():
    try:
        config = load_config()
        generation_start = time.perf_counter()
        data = generate_data(config)
        save_data(data, config)
        generation_time = time.perf_counter() - generation_start
        input_path = BASE_DIR / config["input_file"]
        loaded_data = pd.read_csv(input_path)
        if len(loaded_data) != config["record_count"]:
            raise ValueError("Generated record count does not match configuration.")
        analysis_start = time.perf_counter()
        results = run_analysis(loaded_data, config)
        report_path = save_report(
            results,
            BASE_DIR / config["output_dir"]
        )
        analysis_time = time.perf_counter() - analysis_start
        total_time = generation_time + analysis_time
        print("\nFOOD DELIVERY TRACKER - LEVEL 19")
        print("=" * 40)
        print(f"Records processed: {len(loaded_data):,}")
        print(f"Generation time: {generation_time:.4f} seconds")
        print(f"Analysis time: {analysis_time:.4f} seconds")
        print(f"Total measured time: {total_time:.4f} seconds")
        print("\nANOVA RESULT")
        print(results["anova"]["conclusion"])
        print(f"P-value: {results['anova']['p_value']:.8f}")
        print("\nSKEWNESS")
        for column, value in results["skewness"].items():
            print(f"{column}: {value:.4f}")
        print(f"\nReport saved: {report_path.relative_to(BASE_DIR)}")
        print("Plots saved in the plots/ folder.")
    except (ValueError, FileNotFoundError, OSError, KeyError) as error:
        print(f"Application error: {error}")
        raise
if __name__ == "__main__":
    main()
