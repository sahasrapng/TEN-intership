
import numpy as np
import pandas as pd


REQUIRED_COLUMNS = {
    "booking_id",
    "event_type",
    "city",
    "booking_channel",
    "payment_method",
    "ticket_price",
    "tickets",
    "days_before_event",
    "customer_age",
    "previous_bookings",
    "discount_percent",
    "total_amount",
    "booking_date",
    "booking_completed"
}


def validate_config(config):
    required = {
        "record_count",
        "random_seed",
        "test_size",
        "output_file",
        "model_file",
        "metrics_file",
        "performance_file",
        "statistical_file",
        "min_records",
        "max_records"
    }

    missing = required - set(config)

    if missing:
        raise ValueError(f"Missing configuration keys: {sorted(missing)}")

    count = config["record_count"]

    if isinstance(count, bool) or not isinstance(count, int):
        raise ValueError("record_count must be an integer")

    if not config["min_records"] <= count <= config["max_records"]:
        raise ValueError("record_count is outside the allowed range")

    if not 0 < config["test_size"] < 1:
        raise ValueError("test_size must be between 0 and 1")

    return True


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

    numeric_columns = [
        "ticket_price",
        "tickets",
        "days_before_event",
        "customer_age",
        "previous_bookings",
        "discount_percent",
        "total_amount",
        "booking_completed"
    ]

    for column in numeric_columns:
        if not pd.api.types.is_numeric_dtype(df[column]):
            raise ValueError(f"{column} must be numeric")

        values = df[column].to_numpy(dtype=float)

        if not np.isfinite(values).all():
            raise ValueError(f"{column} contains invalid values")

    nonnegative = [
        "ticket_price",
        "tickets",
        "days_before_event",
        "previous_bookings",
        "discount_percent",
        "total_amount"
    ]

    for column in nonnegative:
        if (df[column] < 0).any():
            raise ValueError(f"{column} cannot contain negative values")

    if (df["ticket_price"] <= 0).any():
        raise ValueError("Ticket price must be positive")

    if not df["customer_age"].between(18, 100).all():
        raise ValueError("Customer age must be between 18 and 100")

    if not df["discount_percent"].between(0, 100).all():
        raise ValueError("Discount must be between 0 and 100")

    if not df["booking_completed"].isin([0, 1]).all():
        raise ValueError("booking_completed must contain only 0 or 1")

    if (df["tickets"] < 1).any():
        raise ValueError("At least one ticket must be booked")

    if df["booking_date"].isna().any():
        raise ValueError("Booking dates cannot be missing")

    return True
