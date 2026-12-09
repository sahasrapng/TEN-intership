import numpy as np
import pandas as pd


REQUIRED_COLUMNS = [
    "product_id",
    "product_name",
    "price",
    "rating",
    "stock"
]


def generate_dirty_dataset(records=10000, seed=42):
    if not isinstance(records, int) or records <= 0:
        raise ValueError("Record count must be positive.")

    rng = np.random.default_rng(seed)

    df = pd.DataFrame({
        "product_id": range(1, records + 1),
        "product_name": [
            f"Product_{i}" for i in range(1, records + 1)
        ],
        "price": rng.uniform(100, 50000, records),
        "rating": rng.uniform(1, 5, records),
        "stock": rng.integers(0, 500, records)
    })

    for column in ["product_name", "price", "rating", "stock"]:
        indices = rng.choice(
            records,
            size=max(1, records // 20),
            replace=False
        )
        df.loc[indices, column] = np.nan

    duplicates = df.sample(
        n=min(50, records),
        random_state=seed
    )

    return pd.concat([df, duplicates], ignore_index=True)


def validate_dataset(df):
    if not isinstance(df, pd.DataFrame) or df.empty:
        raise ValueError("Dataset must be a non-empty DataFrame.")

    missing = [
        col for col in REQUIRED_COLUMNS
        if col not in df.columns
    ]

    if missing:
        raise ValueError(f"Missing columns: {missing}")


def calculate_standard_deviation(df):
    results = {}

    for column in ["price", "rating", "stock"]:
        values = pd.to_numeric(df[column], errors="coerce")

        results[column] = {
            "mean": round(float(values.mean()), 4)
            if values.notna().any() else None,
            "standard_deviation": round(float(values.std()), 4)
            if values.notna().any() else None
        }

    return results


def clean_dataset(df, max_records=10000):
    validate_dataset(df)

    if not isinstance(max_records, int) or max_records <= 0:
        raise ValueError("max_records must be positive.")

    original_count = len(df)
    df = df.head(max_records).copy()

    for column in ["price", "rating", "stock"]:
        df[column] = pd.to_numeric(
            df[column], errors="coerce"
        ).replace([np.inf, -np.inf], np.nan)

    df.loc[df["price"] < 0, "price"] = np.nan
    df.loc[df["stock"] < 0, "stock"] = np.nan

    std_before = calculate_standard_deviation(df)
    missing_before = int(df.isna().sum().sum())

    rows_before_deduplication = len(df)
    df = df.drop_duplicates().reset_index(drop=True)
    duplicates_removed = rows_before_deduplication - len(df)

    # Forward fill, followed by backward fill.
    df = df.ffill().bfill()

    # Fallback for columns that contain only missing values.
    df["product_name"] = df["product_name"].fillna("Unknown")

    for column in ["price", "rating", "stock"]:
        df[column] = df[column].fillna(0)

    missing_after = int(df.isna().sum().sum())
    std_after = calculate_standard_deviation(df)

    report = {
        "original_records": original_count,
        "records_processed": len(df),
        "duplicates_removed": duplicates_removed,
        "missing_values_before_fill": missing_before,
        "missing_values_after_fill": missing_after,
        "standard_deviation_before": std_before,
        "standard_deviation_after": std_after
    }

    return df, report
