import json
import time
from pathlib import Path
import pandas as pd
import requests
from config import load_settings, validate_settings, BASE_DIR
from scraper import scrape_urls

def main():
    start = time.perf_counter()
    settings = validate_settings(load_settings())
    if not settings["target_urls"]:
        raise ValueError(
            "Add at least one permitted public URL "
            "to config/settings.json."
        )
    records = scrape_urls(
        settings["target_urls"],
        settings
    )
    if not records:
        raise ValueError("No structural table records were found.")
    df = pd.DataFrame(records)
    output_path = BASE_DIR / settings["output_file"]
    performance_path = BASE_DIR / settings["performance_file"]
    output_path.parent.mkdir(parents=True, exist_ok=True)
    performance_path.parent.mkdir(parents=True, exist_ok=True)
    df.to_csv(output_path, index=False)
    elapsed = time.perf_counter() - start
    performance = {
        "records_processed": len(df),
        "record_limit": settings["max_records"],
        "execution_time_seconds": round(elapsed, 4),
        "source_count": len(settings["target_urls"])
    }

    with open(performance_path, "w", encoding="utf-8") as file:
        json.dump(performance, file, indent=4)

    print("\nECOMMERCE WEB SCRAPER")
    print("---------------------")
    print(f"Records extracted: {len(df)}")
    print(f"Execution time: {elapsed:.4f} seconds")
    print(f"Output: {output_path}")
    print("Scraping completed successfully.")


if __name__ == "__main__":
    try:
        main()
    except (
        ValueError,
        PermissionError,
        requests.exceptions.RequestException,
        OSError
    ) as error:
        print(f"Scraping error: {error}")
        raise SystemExit(1)
