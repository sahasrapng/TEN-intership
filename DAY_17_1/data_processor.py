import time
import numpy as np
import pandas as pd
from scipy import stats
from sklearn.cluster import KMeans
from sklearn.preprocessing import StandardScaler


def validate_data(df):
    """Validate the scraped dataset."""

    if not isinstance(df, pd.DataFrame):
        raise TypeError("Input must be a DataFrame.")

    if df.empty:
        raise ValueError("Scraped dataset is empty.")

    if len(df.columns) == 0:
        raise ValueError("No columns found.")

    if df.columns.duplicated().any():
        raise ValueError("Duplicate column names found.")

    return True


def clean_data(df):
    """Clean scraped data and identify numeric columns."""

    validate_data(df)

    result = df.copy()

    result.columns = [
        str(column).strip().lower()
        for column in result.columns
    ]

    result = result.dropna(how="all")
    result = result.drop_duplicates()

    # Convert numeric-looking columns.
    excluded = {
        "source_url",
        "table_index",
        "source_row"
    }

    numeric_columns = []

    for column in result.columns:
        if column in excluded:
            continue

        converted = pd.to_numeric(
            result[column],
            errors="coerce"
        )

        valid_count = converted.notna().sum()

        if valid_count > 0 and valid_count / len(result) >= 0.5:
            result[column] = converted
            numeric_columns.append(column)

    # Replace infinite numeric values.
    for column in numeric_columns:
        result[column] = result[column].replace(
            [np.inf, -np.inf],
            np.nan
        )

        median = result[column].median()

        if pd.notna(median):
            result[column] = result[column].fillna(median)

    result = result.reset_index(drop=True)

    return result, numeric_columns


def analyze_data(df, cluster_count=3):
    """Perform statistical analysis and clustering."""

    result, numeric_columns = clean_data(df)

    report = {
        "total_records": int(len(result)),
        "total_columns": int(len(result.columns)),
        "numeric_columns": numeric_columns,
        "statistics": {},
        "cluster_distribution": {}
    }

    for column in numeric_columns:
        values = result[column].dropna().to_numpy(dtype=float)

        if len(values) == 0:
            continue

        report["statistics"][column] = {
            "mean": round(float(np.mean(values)), 4),
            "median": round(float(np.median(values)), 4),
            "std": round(
                float(np.std(values, ddof=1)), 4
            ) if len(values) > 1 else 0.0,
            "skewness": round(
                float(stats.skew(values)), 4
            ) if len(values) > 2 else 0.0
        }

    if len(numeric_columns) >= 2 and len(result) >= 2:
        features = result[numeric_columns].replace(
            [np.inf, -np.inf],
            np.nan
        )

        features = features.fillna(features.median())
        features = features.loc[:, features.nunique() > 1]

        if len(features.columns) >= 2:
            actual_clusters = min(cluster_count, len(result))

            scaler = StandardScaler()
            scaled = scaler.fit_transform(features)

            model = KMeans(
                n_clusters=actual_clusters,
                random_state=42,
                n_init=10
            )

            result["delivery_cluster"] = model.fit_predict(scaled)

            report["cluster_count"] = actual_clusters

            report["cluster_distribution"] = {
                str(key): int(value)
                for key, value in
                result["delivery_cluster"].value_counts().items()
            }
        else:
            report["cluster_note"] = "Insufficient varying numeric columns."
    else:
        report["cluster_note"] = "Insufficient numeric data for clustering."

    return result, report


def process_data(df, cluster_count=3):
    """Process records and measure execution time."""

    start = time.perf_counter()

    result, report = analyze_data(
        df,
        cluster_count=cluster_count
    )

    elapsed = time.perf_counter() - start

    report["processing_time_seconds"] = round(elapsed, 4)
    report["records_per_second"] = round(
        len(result) / elapsed, 2
    ) if elapsed > 0 else None

    return result, report
