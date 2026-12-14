import pandas as pd
import numpy as np

from config import (
    INPUT_FILE,
    CLEANED_FILE,
    REPORT_FILE,
    FILL_METHOD,
    STD_THRESHOLD
)


NUMERIC_COLUMNS = [
    "delivery_time_min",
    "distance_km",
    "order_value",
    "customer_rating",
    "restaurant_prep_min"
]

VALIDATION_RULES = {
    "delivery_time_min": (0, 300),
    "distance_km": (0, 100),
    "order_value": (0, 10000),
    "customer_rating": (1, 5),
    "restaurant_prep_min": (0, 180)
}


def load_data(file_path=INPUT_FILE):
    if not file_path.exists():
        raise FileNotFoundError(f"Dataset not found: {file_path}")

    df = pd.read_csv(file_path)

    if df.empty:
        raise ValueError("Dataset is empty.")

    required = ["order_id"] + NUMERIC_COLUMNS + ["traffic_level"]

    missing_columns = set(required) - set(df.columns)

    if missing_columns:
        raise ValueError(
            f"Missing required columns: {missing_columns}"
        )

    if df["order_id"].isna().any():
        raise ValueError("Order IDs cannot be missing.")

    if df["order_id"].duplicated().any():
        raise ValueError("Duplicate order IDs detected.")

    return df


def examine_data(df):
    return {
        "records": len(df),
        "missing_values": df.isna().sum().to_dict(),
        "duplicates": int(df.duplicated().sum())
    }


def calculate_statistics(df):
    statistics = {}

    for column in NUMERIC_COLUMNS:
        values = pd.to_numeric(df[column], errors="coerce")

        statistics[column] = {
            "mean": float(values.mean()),
            "standard_deviation": float(values.std()),
            "minimum": float(values.min()),
            "maximum": float(values.max())
        }

    return statistics


def detect_outliers(df):
    outlier_report = {}

    for column in NUMERIC_COLUMNS:
        values = pd.to_numeric(df[column], errors="coerce")

        mean = values.mean()
        std = values.std()

        if pd.isna(std) or std == 0:
            outlier_report[column] = 0
            continue

        lower = mean - STD_THRESHOLD * std
        upper = mean + STD_THRESHOLD * std

        outliers = ((values < lower) | (values > upper)).sum()

        outlier_report[column] = int(outliers)

    return outlier_report


def validate_values(df):
    df = df.copy()

    for column, (minimum, maximum) in VALIDATION_RULES.items():
        df[column] = pd.to_numeric(
            df[column], errors="coerce"
        )

        invalid = (
            (df[column] < minimum) |
            (df[column] > maximum)
        )

        df.loc[invalid, column] = np.nan

    valid_traffic = ["Low", "Medium", "High"]

    df["traffic_level"] = df["traffic_level"].where(
        df["traffic_level"].isin(valid_traffic)
    )

    return df


def fill_missing_values(df, method=FILL_METHOD):
    if method not in ["forward", "backward", "both"]:
        raise ValueError("Invalid fill method.")

    df = df.copy()

    if method == "forward":
        df = df.ffill()

    elif method == "backward":
        df = df.bfill()

    else:
        df = df.ffill().bfill()

    return df


def clean_data(df):
    before_missing = int(df.isna().sum().sum())

    validated_df = validate_values(df)

    validated_missing = int(
        validated_df.isna().sum().sum()
    )

    cleaned_df = fill_missing_values(
        validated_df,
        FILL_METHOD
    )

    after_missing = int(
        cleaned_df.isna().sum().sum()
    )

    # Final safety check
    if after_missing > 0:
        raise ValueError(
            "Missing values remain after filling. "
            "Check the dataset for entirely empty columns."
        )

    return cleaned_df, {
        "missing_before": before_missing,
        "missing_after_validation": validated_missing,
        "missing_after_cleaning": after_missing
    }


def save_report(
    original_df,
    cleaned_df,
    statistics,
    outliers,
    cleaning_info
):
    REPORT_FILE.parent.mkdir(parents=True, exist_ok=True)

    with open(REPORT_FILE, "w", encoding="utf-8") as file:

        file.write("FOOD DELIVERY DATA QUALITY REPORT\n")
        file.write("=" * 45 + "\n\n")

        file.write(f"Total records: {len(original_df)}\n")

        file.write("\nMISSING VALUE ANALYSIS\n")

        for column, count in (
            original_df.isna().sum().items()
        ):
            file.write(f"{column}: {count}\n")

        file.write("\nSTANDARD DEVIATION ANALYSIS\n")

        for column, values in statistics.items():
            file.write(
                f"{column}: Mean={values['mean']:.2f}, "
                f"Std={values['standard_deviation']:.2f}\n"
            )

        file.write("\nOUTLIER ANALYSIS\n")

        for column, count in outliers.items():
            file.write(f"{column}: {count} outliers\n")

        file.write("\nCLEANING SUMMARY\n")

        for key, value in cleaning_info.items():
            file.write(f"{key}: {value}\n")

        file.write(
            f"\nFinal records: {len(cleaned_df)}\n"
        )
        file.write(
            f"Remaining missing values: "
            f"{cleaned_df.isna().sum().sum()}\n"
        )
        file.write(f"Fill strategy: {FILL_METHOD}\n")

    print(f"Quality report saved: {REPORT_FILE}")
