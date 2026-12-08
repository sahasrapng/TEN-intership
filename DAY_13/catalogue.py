import pandas as pd
import numpy as np
from scipy import stats
from sklearn.cluster import KMeans
from sklearn.preprocessing import StandardScaler
from config import validate_catalogue

def analyze_catalogue(data, cluster_count=3):

    if cluster_count < 1 or cluster_count > len(data):
        raise ValueError("Invalid cluster count.")

    df = validate_catalogue(data)

    # Statistical analysis using SciPy
    price_statistics = stats.describe(
        df["price"].to_numpy()
    )

    # Product feature selection
    features = df[
        ["price", "rating", "stock", "units_sold"]
    ].copy()

    # Numerical scaling
    scaler = StandardScaler()
    scaled_features = scaler.fit_transform(features)

    if not np.isfinite(scaled_features).all():
        raise ValueError("Invalid numerical features.")

    # Product clustering
    model = KMeans(
        n_clusters=cluster_count,
        random_state=42,
        n_init=10
    )

    df["cluster"] = model.fit_predict(scaled_features)

    # Category analysis
    category_summary = (
        df.groupby("category")
        .agg(
            product_count=("product_id", "count"),
            average_price=("price", "mean"),
            total_stock=("stock", "sum"),
            total_sales=("units_sold", "sum")
        )
        .reset_index()
    )
    summary = {
        "total_products": int(len(df)),
        "average_price": float(df["price"].mean()),
        "maximum_price": float(df["price"].max()),
        "minimum_price": float(df["price"].min()),
        "average_rating": float(df["rating"].mean()),
        "total_stock": int(df["stock"].sum()),
        "total_units_sold": int(df["units_sold"].sum()),
        "price_standard_deviation": float(
            np.std(df["price"].to_numpy())
        ),
        "scipy_price_mean": float(price_statistics.mean),
        "cluster_count": int(cluster_count)
    }

    return df, category_summary, summary
