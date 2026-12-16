import time
import logging
import pandas as pd
import config
from data_generator import generate_customer_data
from clustering import run_clustering, validate_data
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s"
)
logger = logging.getLogger(__name__)
def main():
    start_time = time.perf_counter()
    try:
        config.DATA_DIR.mkdir(parents=True, exist_ok=True)
        config.OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
        if config.INPUT_FILE.exists():
            logger.info("Loading existing customer dataset.")
            df = pd.read_csv(config.INPUT_FILE)
        else:
            logger.info("Generating synthetic customer dataset.")
            df = generate_customer_data(config.N_RECORDS)
            df.to_csv(config.INPUT_FILE, index=False)

        validate_data(df)

        logger.info("Records loaded: %s", len(df))

        best_k, scores, summary = run_clustering(
            df,
            config.OUTPUT_DIR,
            config
        )

        elapsed = time.perf_counter() - start_time

        with open(
            config.OUTPUT_DIR / "performance.txt",
            "w",
            encoding="utf-8"
        ) as file:
            file.write(f"Records processed: {len(df)}\n")
            file.write(f"Optimal clusters: {best_k}\n")
            file.write(f"Execution time: {elapsed:.4f} seconds\n")

        logger.info("Optimal number of clusters: %s", best_k)
        logger.info("\nSilhouette results:\n%s", scores)
        logger.info("\nCustomer summary:\n%s", summary)
        logger.info("Execution time: %.4f seconds", elapsed)
        logger.info("All outputs saved successfully.")

    except (ValueError, TypeError, KeyError, OSError) as error:
        logger.error("Processing failed: %s", error)
        raise

    except Exception:
        logger.exception("Unexpected processing error.")
        raise


if __name__ == "__main__":
    main()
