
import numpy as np
import pandas as pd


def calculate_statistics(df):
    columns = [
        "customer_age",
        "ticket_price",
        "tickets",
        "venue_capacity"
    ]

    report = {}

    for column in columns:
        values = pd.to_numeric(
            df[column], errors="coerce"
        ).dropna()

        if values.empty:
            report[column] = {
                "mean": None,
                "variance": None,
                "std_deviation": None
            }
            continue

        report[column] = {
            "mean": float(values.mean()),
            "variance": float(values.var(ddof=1))
            if len(values) > 1 else 0.0,
            "std_deviation": float(values.std(ddof=1))
            if len(values) > 1 else 0.0
        }

    return report


def dataset_quality(df):
    return {
        "total_records": int(len(df)),
        "missing_values": int(df.isna().sum().sum()),
        "duplicate_booking_ids": int(
            df["booking_id"].duplicated().sum()
        )
    }
