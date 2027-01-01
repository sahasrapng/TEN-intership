import numpy as np
import pandas as pd


def generate_data(record_count, random_seed=42):

    if not isinstance(record_count, int) or record_count <= 0:
        raise ValueError("Invalid record count")

    rng = np.random.default_rng(random_seed)

    events = [
        "Concert",
        "Sports",
        "Theatre",
        "Comedy",
        "Festival"
    ]

    event_category = rng.choice(events, record_count)

    ticket_price = rng.uniform(200, 5000, record_count)

    tickets_booked = rng.integers(1, 11, record_count)

    discount_percent = rng.uniform(0, 25, record_count)

    booking_date = pd.Timestamp("2025-01-01") + pd.to_timedelta(
        rng.integers(0, 365, record_count),
        unit="D"
    )

    service_fee = ticket_price * tickets_booked * 0.05

    discount_amount = (
        ticket_price * tickets_booked
        * discount_percent / 100
    )

    booking_amount = (
        ticket_price * tickets_booked
        + service_fee
        - discount_amount
    )

    return pd.DataFrame({
        "booking_id": np.arange(1, record_count + 1),
        "event_category": event_category,
        "ticket_price": np.round(ticket_price, 2),
        "tickets_booked": tickets_booked,
        "discount_percent": np.round(discount_percent, 2),
        "booking_date": booking_date,
        "service_fee": np.round(service_fee, 2),
        "discount_amount": np.round(discount_amount, 2),
        "booking_amount": np.round(booking_amount, 2)
    })
