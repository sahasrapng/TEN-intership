import pandas as pd


def engineer_features(data):

    if data.empty:
        raise ValueError("Dataset cannot be empty")

    required = [
        "ticket_price",
        "tickets_booked",
        "discount_percent",
        "booking_date",
        "service_fee",
        "discount_amount"
    ]

    missing = set(required) - set(data.columns)

    if missing:
        raise ValueError(f"Missing columns: {missing}")

    df = data.copy()

    if (df["tickets_booked"] <= 0).any():
        raise ValueError("Tickets booked must be positive")

    if (df["ticket_price"] <= 0).any():
        raise ValueError("Ticket price must be positive")

    df["gross_amount"] = (
        df["ticket_price"] * df["tickets_booked"]
    )

    df["average_ticket_cost"] = (
        df["gross_amount"] / df["tickets_booked"]
    )

    df["discount_ratio"] = (
        df["discount_amount"] / df["gross_amount"]
    )

    df["service_fee_ratio"] = (
        df["service_fee"] / df["gross_amount"]
    )

    df["booking_day"] = df["booking_date"].dt.day

    df["booking_month"] = df["booking_date"].dt.month

    df["booking_weekday"] = (
        df["booking_date"].dt.dayofweek
    )

    df["booking_quarter"] = (
        df["booking_date"].dt.quarter
    )

    df["is_weekend"] = (
        df["booking_weekday"] >= 5
    ).astype(int)

    df["price_per_ticket"] = (
        df["booking_amount"] / df["tickets_booked"]
    )

    df["discount_per_ticket"] = (
        df["discount_amount"] / df["tickets_booked"]
    )

    df["fee_per_ticket"] = (
        df["service_fee"] / df["tickets_booked"]
    )

    return df
