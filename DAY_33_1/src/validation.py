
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
    "record_origin",
}


def validate_bookings(df):
    if not isinstance(df, pd.DataFrame):
        raise ValueError("Input must be a pandas DataFrame")

    missing = REQUIRED_COLUMNS - set(df.columns)

    if missing:
        raise ValueError(f"Missing columns: {sorted(missing)}")

    if df.empty:
        raise ValueError("Booking data cannot be empty")

    if df["booking_id"].isna().any():
        raise ValueError("Booking IDs cannot be missing")

    if df["booking_id"].duplicated().any():
        raise ValueError("Booking IDs must be unique")

    for column in ["ticket_price", "tickets_sold", "revenue"]:
        values = pd.to_numeric(df[column], errors="coerce")

        if values.isna().any():
            raise ValueError(f"{column} contains invalid values")

        if not np.isfinite(values).all():
            raise ValueError(f"{column} contains non-finite values")

        if (values < 0).any():
            raise ValueError(f"{column} cannot contain negative values")

    if (df["ticket_price"] <= 0).any():
        raise ValueError("Ticket prices must be positive")

    if (df["tickets_sold"] <= 0).any():
        raise ValueError("Tickets sold must be positive")

    booking_dates = pd.to_datetime(
        df["booking_date"],
        errors="coerce",
    )

    if booking_dates.isna().any():
        raise ValueError("Invalid booking dates")

    if df["event_name"].isna().any() or df["event_name"].astype(str).str.strip().eq("").any():
        raise ValueError("Event names cannot be empty")

    if df["record_origin"].isna().any():
        raise ValueError("Record origin cannot be missing")

    allowed_origins = {"scraped", "synthetic"}

    if not set(df["record_origin"].unique()).issubset(allowed_origins):
        raise ValueError("Invalid record origin")

    return True
