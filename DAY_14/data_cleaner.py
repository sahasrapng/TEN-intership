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

    data = {
        "product_id": range(1, records + 1),
        "product_name": [
            f"Product_{i}" for i in range(1, records + 1)
        ],
        "price": rng.uniform(100, 50000, records),
        "rating": rng.uniform(1, 5, records),
        "stock": rng.integers(0, 500, records)
    }

    df = pd.DataFrame(data)

    # Introduce missing values to simulate a dirty dataset.
    for column in ["product_name", "price", "rating", "stock"]:
        missing_indices = rng.choice(
            records,
            size=max(1, records // 20),
            replace=False
        )
        df.loc[missing_indices, column] = np.nan

    # Introduce duplicate records.
    duplicate_count = min(50, records)
    duplicates = df.sample(
        n=duplicate_count,
        random_state=seed
    )

    return pd.concat(
        [df, duplicates],
        ignore_index=True
    )


def validate_dataset(df):
    if not isinstance(df, pd.DataFrame):
        raise ValueError("Input must be a pandas DataFrame.")

    if df.empty:
        raise ValueError("Dataset cannot be empty.")

    missing_columns = [
        column for column in REQUIRED_COLUMNS
        if column not in df.columns
    ]

    if missing_columns:
        raise ValueError(
            f"Missing required columns: {missing_columns}"
        )

    return True


def calculate_standard_deviation(df):
    numeric_columns = ["price", "rating", "stock"]

    results = {}

    for column in numeric_columns:
        values = pd.to_numeric(
            df[column],
            errors="coerce"
        )

        results[column] = {
            "mean": round(float(values.mean()), 4)
            if values.notna().any() else None,
            "standard_deviation": round(
                float(values.std()),
                4
            ) if values.notna().any() else None
        }

    return results


def clean_dataset(df, max_records=10000):
    validate_dataset(df)

    if not isinstance(max_records, int) or max_records <= 0:
        raise ValueError("max_records must be positive.")

    original_count = len(df)

    df = df.head(max_records).copy()

    df = df.drop_duplicates().reset_index(drop=True)

    for column in ["price", "rating", "stock"]:
        df[column] = pd.to_numeric(
            df[column],
            errors="coerce"
        )

        df[column] = df[column].replace(
            [np.inf, -np.inf],
            np.nan
        )

    # Replace invalid negative values with missing values.
    df.loc[df["price"] < 0, "price"] = np.nan
    df.loc[df["stock"] < 0, "stock"] = np.nan

    before_fill = int(df.isna().sum().sum())

    # Apply forward fill followed by backward fill.
    df = df.ffill().bfill()

    # Handle columns that were entirely empty.
    df["product_name"] = df["product_name"].fillna("Unknown")

    for column in ["price", "rating", "stock"]:
        df[column] = df[column].fillna(0)

    after_fill = int(df.isna().sum().sum())

    report = {
        "original_records": original_count,
        "records_processed": len(df),
        "duplicates_removed": original_count - min(
            original_count, max_records
        ) + max(
            0,
            min(original_count, max_records) - len(df)
        ),
        "missing_values_before_fill": before_fill,
        "missing_values_after_fill": after_fill,
        "standard_deviation_before": calculate_standard_deviation(
            df
        )
    }

    report["standard_deviation_after"] = calculate_standard_deviation(
        df
    )

    return df, report
