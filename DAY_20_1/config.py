from pathlib import Path
BASE_DIR = Path(__file__).resolve().parent

DATA_DIR = BASE_DIR / "data"
OUTPUT_DIR = BASE_DIR / "output"

INPUT_FILE = DATA_DIR / "food_delivery_sales.csv"

N_RECORDS = 40000
RANDOM_STATE = 42

DATE_FORMAT = "%Y-%m-%d"

CURRENCY_SYMBOL = "₹"

PAGE_TITLE = "Food Delivery Sales Analytics"
PAGE_ICON = "🍔"

MAX_UPLOAD_SIZE_MB = 20
