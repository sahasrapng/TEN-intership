import time
import numpy as np
import pandas as pd

from scipy import stats
from sklearn.cluster import KMeans
from sklearn.preprocessing import StandardScaler


REQUIRED_COLUMNS = [
    "order_id",
    "distance_km",
    "preparation_time",
    "delivery_time",
    "order_value",
    "customer_rating"
]


def generate_data(record_count=25000, seed=42):
    """Generate synthetic food delivery records."""

    if not isinstance(record_count, int) or isinstance(record_count, bool):
        raise ValueError("Record count must be an integer.")

    if record_count <= 0:
        raise ValueError("Record count must be positive.")

    rng = np.random.default_rng(seed)

    distance = rng.uniform(0.5, 20, record_count)
    preparation = rng.integers(5, 45, record_count)

    traffic_factor = rng.uniform(0.8, 2.0, record_count)
    delivery = (
        distance * traffic_factor * 3 + preparation + rng.normal(5, 4, record_count)
    )

    delivery = np.clip(delivery, 5, 180)

    data = pd.DataFrame({
        "order_id": np.arange(1, record_count + 1),
        "distance_km": np.round(distance, 2),
        "preparation_time": preparation,
        "delivery_time": np.round(delivery, 2),
        "order_value": np.round(rng.uniform(100, 1500, record_count), 2),
        "customer_rating": rng.integers(1, 6, record_count)
    })

    return data


def validate_data(df):
    """Validate input data before processing."""

    if not isinstance(df, pd.DataFrame):
        raise TypeError("Input must be a pandas DataFrame.")

    if df.empty:
        raise ValueError("Dataset cannot be empty.")

    missing = set(REQUIRED_COLUMNS) - set(df.columns)

    if missing:
        raise ValueError(f"Missing columns: {sorted(missing)}")

    if df[REQUIRED_COLUMNS].isnull().any().any():
        raise ValueError("Dataset contains missing values.")

    numeric_columns = REQUIRED_COLUMNS

    for column in numeric_columns:
        if not pd.api.types.is_numeric_dtype(df[column]):
            raise ValueError(f"{column} must contain numeric values.")

        if not np.isfinite(df[column].to_numpy(dtype=float)).all():
            raise ValueError(f"{column} contains non-finite values.")

    if df["order_id"].duplicated().any():
        raise ValueError("Duplicate order IDs found.")

    if (df["order_id"] <= 0).any():
        raise ValueError("Order IDs must be positive.")

    if (df["distance_km"] <= 0).any():
        raise ValueError("Distance must be positive.")

    if (df["preparation_time"] < 0).any():
        raise ValueError("Preparation time cannot be negative.")

    if (df["delivery_time"] <= 0).any():
        raise ValueError("Delivery time must be positive.")

    if (df["order_value"] <= 0).any():
        raise ValueError("Order value must be positive.")

    if not df["customer_rating"].between(1, 5).all():
        raise ValueError("Customer rating must be between 1 and 5.")

    return True


def analyze_data(df, delay_threshold=45, cluster_count=3):
    """Perform statistical analysis and delivery clustering."""

    validate_data(df)

    if not isinstance(delay_threshold, (int, float)):
        raise ValueError("Delay threshold must be numeric.")

    if not np.isfinite(delay_threshold) or delay_threshold <= 0:
        raise ValueError("Delay threshold must be positive and finite.")

    if (
        not isinstance(cluster_count, int)
        or isinstance(cluster_count, bool)
        or cluster_count < 1
        or cluster_count > len(df)
    ):
        raise ValueError("Invalid cluster count.")

    result = df.copy()

    # Feature engineering
    result["total_order_time"] = (
        result["preparation_time"] + result["delivery_time"]
    )

    result["delivery_speed"] = (
        result["distance_km"] / result["delivery_time"]
    )

    result["is_delayed"] = (
        result["delivery_time"] > delay_threshold
    )

    result["value_per_km"] = (
        result["order_value"] / result["distance_km"]
    )

    # Statistical analysis using SciPy
    delivery_times = result["delivery_time"].to_numpy()

    mean_delivery = float(np.mean(delivery_times))
    median_delivery = float(np.median(delivery_times))
    std_delivery = float(np.std(delivery_times, ddof=1)) if len(df) > 1 else 0.0

    skewness = float(stats.skew(delivery_times)) if len(df) > 2 else 0.0

    # Machine learning: segment deliveries
    features = result[
        ["distance_km", "preparation_time", "delivery_time"]
    ]

    scaler = StandardScaler()
    scaled_features = scaler.fit_transform(features)

    model = KMeans(
        n_clusters=cluster_count,
        random_state=42,
        n_init=10
    )

    result["delivery_cluster"] = model.fit_predict(scaled_features)

    report = {
        "total_records": int(len(result)),
        "average_delivery_time": round(mean_delivery, 2),
        "median_delivery_time": round(median_delivery, 2),
        "delivery_time_std": round(std_delivery, 2),
        "delivery_time_skewness": round(skewness, 4),
        "delayed_orders": int(result["is_delayed"].sum()),
        "delay_percentage": round(
            float(result["is_delayed"].mean() * 100), 2
        ),
        "average_order_value": round(
            float(result["order_value"].mean()), 2
        ),
        "average_customer_rating": round(
            float(result["customer_rating"].mean()), 2
        ),
        "cluster_count": int(cluster_count),
        "cluster_distribution": {
            str(key): int(value)
            for key, value in result["delivery_cluster"].value_counts().items()
        }
    }

    return result, report


def process_deliveries(
    df,
    delay_threshold=45,
    cluster_count=3
):
    """Process records and measure processing time."""

    start_time = time.perf_counter()

    processed, report = analyze_data(
        df,
        delay_threshold=delay_threshold,
        cluster_count=cluster_count
    )

    elapsed = time.perf_counter() - start_time

    report["processing_time_seconds"] = round(elapsed, 4)
    report["records_per_second"] = round(
        len(df) / elapsed, 2
    ) if elapsed > 0 else None

    return processed, report
