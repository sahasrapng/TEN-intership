from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent

DATA_DIR = BASE_DIR / "data"
OUTPUT_DIR = BASE_DIR / "output"

DATABASE_FILE = DATA_DIR / "food_delivery.db"
REPORT_FILE = OUTPUT_DIR / "sql_performance_report.txt"

CUSTOMER_COUNT = 30000
RESTAURANT_COUNT = 1000
ORDER_COUNT = 30000
PAYMENT_COUNT = 28000

RANDOM_SEED = 42

BATCH_SIZE = 5000
