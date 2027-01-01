import logging
from pathlib import Path

from src.validation import load_config
from src.data_generator import generate_data
from src.analysis import run_analysis
from src.performance import (
    PerformanceTracker,
    save_performance
)


logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s"
)


def main():
    tracker = PerformanceTracker()
    tracker.start()

    try:
        config = load_config()

        logging.info("Generating ticket booking records")

        data = generate_data(
            config["record_count"],
            config["random_seed"]
        )

        output_path = Path(config["output_file"])
        output_path.parent.mkdir(
            parents=True,
            exist_ok=True
        )

        data.to_csv(output_path, index=False)

        logging.info("Generated %s records", len(data))

        report = run_analysis(data, config)

        execution_time = tracker.stop()

        save_performance(
            len(data),
            execution_time,
            config["performance_file"]
        )

        logging.info(
            "Execution completed in %.4f seconds",
            execution_time
        )

        logging.info(
            "ANOVA p-value: %.6f",
            report["anova_analysis"]["p_value"]
        )

        logging.info("All outputs generated successfully")

    except (ValueError, FileNotFoundError, OSError, RuntimeError):
        logging.exception("Pipeline execution failed")
        raise


if __name__ == "__main__":
    main()
