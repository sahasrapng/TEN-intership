from pathlib import Path
BASE_DIR = Path(__file__).resolve().parent
DATA_DIR = BASE_DIR / "data"
OUTPUT_DIR = BASE_DIR / "output"
INPUT_FILE = DATA_DIR / "food_delivery_customers.csv"
N_RECORDS = 40000
RANDOM_STATE = 42
MIN_CLUSTERS = 2
MAX_CLUSTERS = 7
# Silhouette calculation uses a sample to avoid
# expensive calculations on all 40,000 records.
SILHOUETTE_SAMPLE_SIZE = 3000
TEST_SIZE = 0.2
