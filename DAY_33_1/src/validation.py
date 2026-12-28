
import numpy as np
import pandas as pd


REQUIRED_COLUMNS = {
    "booking_id",
    "event_name",
    "event_type",
    "city",
    "venue",
    "ticket_price",
    "tickets_sold",
    "booking_date",
    "revenue",
    "record_origin"
}


def validate_bookings(df):
    missing = REQUIRED_COLUMNS - set(df.columns)

    if missing:
        raise ValueError(f"Missing columns: {sorted(missing)}")

    if df.empty:
        raise ValueError("Booking dataset cannot be empty")

    if df["booking_id"].isna().any():
        raise ValueError("Booking IDs cannot be missing")

    if df["booking_id"].duplicated().any():
        raise ValueError("Duplicate booking IDs found")

    for column in ["ticket_price", "tickets_sold", "revenue"]:
        if not pd.api.types.is_numeric_dtype(df[column]):
            raise ValueError(f"{column} must be numeric")

        values = df[column].to_numpy(dtype=float)

        if not np.isfinite(values).all():
            raise ValueError(f"{column} contains invalid values")

        if (values < 0).any():
            raise ValueError(f"{column} cannot be negative")

    if (df["ticket_price"] <= 0).any():
        raise ValueError("Ticket price must be positive")

    if (df["tickets_sold"] <= 0).any():
        raise ValueError("Tickets sold must be positive")

    if not pd.api.types.is_datetime64_any_dtype(df["booking_date"]):
        raise ValueError("booking_date must be datetime")

    if not df["record_origin"].isin(["scraped", "synthetic"]).all():
        raise ValueError("Invalid record origin")

    return True
