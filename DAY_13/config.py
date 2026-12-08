import json
from pathlib import Path
BASE_DIR = Path(__file__).parent

def load_settings():
    path = BASE_DIR / "config" / "settings.json"

    with open(path, "r", encoding="utf-8") as file:
        return json.load(file)

def validate_catalogue(df):
    required = [
        "product_id",
        "product_name",
        "category",
        "price",
        "rating",
        "stock",
        "units_sold"
    ]

    if df.empty:
        raise ValueError("Product catalogue is empty.")

    missing = set(required) - set(df.columns)

    if missing:
        raise ValueError(f"Missing columns: {missing}")

    df = df[required].copy()

    if df["product_id"].isna().any():
        raise ValueError("Product IDs cannot be empty.")

    if df["product_id"].duplicated().any():
        raise ValueError("Duplicate product IDs found.")

    for column in ["price", "rating", "stock", "units_sold"]:
        df[column] = __import__("pandas").to_numeric(
            df[column], errors="coerce"
        )

    if df.isnull().any().any():
        raise ValueError("Missing or invalid product values.")

    if df["product_id"].duplicated().any():
        raise ValueError("Duplicate product IDs found.")

    if (df["price"] < 0).any():
        raise ValueError("Price cannot be negative.")

    if not df["rating"].between(0, 5).all():
        raise ValueError("Rating must be between 0 and 5.")

    if (df["stock"] < 0).any():
        raise ValueError("Stock cannot be negative.")

    if (df["units_sold"] < 0).any():
        raise ValueError("Units sold cannot be negative.")

    for column in ["product_name", "category"]:
        if (df[column].astype(str).str.strip() == "").any():
            raise ValueError(f"{column} cannot be blank.")
    return df
