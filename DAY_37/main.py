import json
import time
from pathlib import Path

from src.validation import load_config
from src.data_generator import generate_movies, generate_ratings, save_dataset
from src.recommender import build_recommender, recommend_movies


def run_pipeline(config_path="config.json"):
    total_start = time.perf_counter()
    config = load_config(config_path)

    generation_start = time.perf_counter()

    movies = generate_movies(
        config["movie_count"],
        config["random_seed"]
    )
    ratings = generate_ratings(
        config["record_count"],
        config["movie_count"],
        config["user_count"],
        config["random_seed"],
        config["start_date"],
        config["end_date"]
    )

    save_dataset(
        movies,
        ratings,
        config["movies_file"],
        config["ratings_file"]
    )

    generation_seconds = time.perf_counter() - generation_start

    model_start = time.perf_counter()
    model = build_recommender(movies, ratings)
    model_seconds = time.perf_counter() - model_start

    recommendation_start = time.perf_counter()
    sample_title = movies.iloc[0]["title"]
    recommendations = recommend_movies(model, sample_title, top_n=10)
    recommendation_seconds = time.perf_counter() - recommendation_start

    total_seconds = time.perf_counter() - total_start

    report = {
        "records_processed": len(ratings),
        "movies_processed": len(movies),
        "generation_seconds": round(generation_seconds, 4),
        "model_build_seconds": round(model_seconds, 4),
        "recommendation_seconds": round(recommendation_seconds, 4),
        "total_seconds": round(total_seconds, 4)
    }

    report_path = Path(config["performance_file"])
    report_path.parent.mkdir(parents=True, exist_ok=True)
    report_path.write_text(json.dumps(report, indent=4), encoding="utf-8")

    print("Movie Recommendation pipeline completed.")
    print(json.dumps(report, indent=4))
    print(f"\nSample recommendations for: {sample_title}")
    print(recommendations.to_string(index=False))

    return report


if __name__ == "__main__":
    run_pipeline()
