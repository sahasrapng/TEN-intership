import json
from pathlib import Path
import pandas as pd

CONFIG_PATH = Path(__file__).parent / "config" / "settings.json"


def load_config():
    with open(CONFIG_PATH, "r", encoding="utf-8") as file:
        return json.load(file)


def validate_data(df):
    required = [
        "date",
        "department",
        "appointments",
        "revenue"
    ]

    if df.empty:
        raise ValueError("Dataset is empty.")

    missing = set(required) - set(df.columns)

    if missing:
        raise ValueError(f"Missing columns: {missing}")

    df = df.copy()

    df["date"] = pd.to_datetime(
        df["date"], errors="coerce"
    )

    for column in ["appointments", "revenue"]:
        df[column] = pd.to_numeric(
            df[column], errors="coerce"
        )

    if df.isnull().any().any():
        raise ValueError("Dataset contains missing or invalid values.")

    if (df["appointments"] < 0).any():
        raise ValueError("Appointments cannot be negative.")

    if (df["revenue"] < 0).any():
        raise ValueError("Revenue cannot be negative.")

    if (df["department"].astype(str).str.strip() == "").any():
        raise ValueError("Department cannot be empty.")

    return df
