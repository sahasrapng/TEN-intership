import json
import time
from pathlib import Path

import pandas as pd

from src.data_generator import generate_movies, save_movies
from src.recommender import MovieRecommender
from src.scraper import scrape_public_tables
from src.validation import load_config


def main():
    total_start = time.perf_counter()
    config = load_config()

    timings = {}

    # Generate the 125,000-record movie dataset.
    start = time.perf_counter()

    movies = generate_movies(
        record_count=config["record_count"],
        random_seed=config["random_seed"]
    )
    save_movies(movies, config["output_file"])

    timings["data_generation_seconds"] = round(
        time.perf_counter() - start, 4
    )

    # Build the content-based recommendation model.
    start = time.perf_counter()

    recommender = MovieRecommender()
    recommender.fit(movies)

    timings["model_training_seconds"] = round(
        time.perf_counter() - start, 4
    )

    # Run a sample recommendation to verify the model.
    start = time.perf_counter()

    sample_title = movies.iloc[0]["title"]
    recommendations = recommender.recommend(
        sample_title,
        n_recommendations=5
    )

    timings["recommendation_seconds"] = round(
        time.perf_counter() - start, 4
    )

    # Scraping is optional to keep normal runs and CI reproducible.
    scrape_result = {
        "enabled": config["scrape_enabled"],
        "table_count": 0,
        "row_count": 0,
        "files": []
    }

    if config["scrape_enabled"]:
        start = time.perf_counter()

        scrape_result = scrape_public_tables(
            url=config["scrape_url"],
            output_dir=config["scrape_output_dir"],
            timeout=config["request_timeout"],
            max_rows=config["max_scraped_rows"],
            user_agent=config["user_agent"]
        )
        scrape_result["enabled"] = True

        timings["scraping_seconds"] = round(
            time.perf_counter() - start, 4
        )

    timings["total_seconds"] = round(
        time.perf_counter() - total_start, 4
    )

    performance = {
        "project": "Movie Recommendation App",
        "record_count": len(movies),
        "sample_movie": sample_title,
        "sample_recommendations": len(recommendations),
        "timings": timings,
        "scraping": scrape_result
    }

    performance_path = Path(config["performance_file"])
    performance_path.parent.mkdir(parents=True, exist_ok=True)

    with performance_path.open("w", encoding="utf-8") as file:
        json.dump(performance, file, indent=4)

    print(f"Processed {len(movies):,} movie records.")
    print(f"Sample movie: {sample_title}")
    print(f"Recommendations generated: {len(recommendations)}")
    print("Performance report:", performance_path)
    print(json.dumps(timings, indent=4))


if __name__ == "__main__":
    main()
