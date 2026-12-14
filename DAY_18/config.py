from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent

INPUT_FILE = BASE_DIR / "data" / "food_delivery_dirty.csv"
OUTPUT_DIR = BASE_DIR / "output"

CLEANED_FILE = OUTPUT_DIR / "cleaned_food_delivery.csv"
REPORT_FILE = OUTPUT_DIR / "data_quality_report.txt"

RECORD_COUNT = 30000

FILL_METHOD = "both"
STD_THRESHOLD = 3
RANDOM_SEED = 42
