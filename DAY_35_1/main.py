import logging
from pathlib import Path

from src.validation import load_config
from src.data_generator import generate_data
from src.feature_engineering import engineer_features
from src.model import train_model
from src.performance import PerformanceTracker, save_performance


logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s"
)


def main():

    tracker = PerformanceTracker()
    tracker.start()

    try:
        config = load_config()

        logging.info("Generating ticket booking dataset")

        data = generate_data(
            config["record_count"],
            config["random_seed"]
        )

        logging.info("Engineering helper variables")

        data = engineer_features(data)

        output_path = Path(config["output_file"])
        output_path.parent.mkdir(parents=True, exist_ok=True)

        data.to_csv(output_path, index=False)

        logging.info("Training regression models")

        results = train_model(data, config)

        execution_time = tracker.stop()

        save_performance(
            len(data),
            execution_time,
            config["performance_file"]
        )

        logging.info("Execution time: %.4f seconds", execution_time)

        for name, metrics in results.items():
            logging.info(
                "%s R2: %.4f",
                name,
                metrics["r2_score"]
            )

        logging.info("Pipeline completed successfully")

    except (ValueError, FileNotFoundError, OSError, RuntimeError):
        logging.exception("Pipeline failed")
        raise


if __name__ == "__main__":
    main()
