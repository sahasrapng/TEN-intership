
import numpy as np
import pandas as pd


def generate_bookings(config):
    count = config["record_count"]
    rng = np.random.default_rng(config["random_seed"])

    if not isinstance(count, int) or count <= 0:
        raise ValueError("record_count must be a positive integer")

    df = pd.DataFrame({
        "booking_id": np.arange(1, count + 1),
        "event_id": rng.integers(100, 500, count),
        "customer_age": rng.integers(18, 65, count),
        "ticket_price": rng.uniform(200, 5000, count).round(2),
        "tickets": rng.integers(1, 6, count),
        "venue_capacity": rng.integers(500, 20000, count),
        "city": rng.choice(
            ["Hyderabad", "Chennai", "Bangalore", "Mumbai", "Delhi"],
            count
        ),
        "booking_status": rng.choice(
            ["Confirmed", "Pending", "Cancelled"],
            count
        ),
        "event_date": pd.date_range(
            "2026-01-01", periods=count, freq="min"
        ).astype(str)
    })

    # Introduce missing values
    missing_pct = config["missing_value_percentage"]
    if not 0 <= missing_pct <= 100:
        raise ValueError("Invalid missing percentage")

    missing_count = int(count * missing_pct / 100)

    for column in [
        "customer_age",
        "ticket_price",
        "tickets",
        "city",
        "booking_status"
    ]:
        indices = rng.choice(
            count,
            size=min(missing_count, count),
            replace=False
        )
        df.loc[indices, column] = np.nan

    # Introduce duplicate booking IDs
    duplicate_pct = config["duplicate_percentage"]
    if not 0 <= duplicate_pct <= 100:
        raise ValueError("Invalid duplicate percentage")

    duplicate_count = int(count * duplicate_pct / 100)

    if duplicate_count > 0:
        target_indices = rng.choice(
            np.arange(1, count),
            size=duplicate_count,
            replace=False
        )
        source_indices = rng.integers(
            0, count, size=duplicate_count
        )

        df.loc[target_indices, "booking_id"] = (
            df.loc[source_indices, "booking_id"].to_numpy()
        )

    # Introduce ticket-price outliers
    outlier_pct = config["outlier_percentage"]
    if not 0 <= outlier_pct <= 100:
        raise ValueError("Invalid outlier percentage")

    outlier_count = int(count * outlier_pct / 100)

    if outlier_count > 0:
        indices = rng.choice(
            count, size=outlier_count, replace=False
        )
        df.loc[indices, "ticket_price"] = rng.uniform(
            50000, 100000, outlier_count
        )

    return df
