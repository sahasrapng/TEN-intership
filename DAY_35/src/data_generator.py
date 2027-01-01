import numpy as np
import pandas as pd


def generate_data(record_count, random_seed=42):
    if not isinstance(record_count, int) or record_count <= 0:
        raise ValueError("Record count must be a positive integer")

    rng = np.random.default_rng(random_seed)

    categories = np.array([
        "Concert",
        "Sports",
        "Theatre",
        "Comedy",
        "Festival"
    ])

    event_categories = rng.choice(
        categories,
        size=record_count
    )

    ticket_prices = np.round(
        rng.lognormal(
            mean=5.0,
            sigma=0.45,
            size=record_count
        ),
        2
    )

    tickets_booked = rng.integers(
        1,
        11,
        size=record_count
    )

    discounts = rng.choice(
        [0, 5, 10, 15, 20],
        size=record_count
    )

    booking_amount = (
        ticket_prices
        * tickets_booked
        * (1 - discounts / 100)
    )

    booking_dates = pd.date_range(
        start="2025-01-01",
        periods=record_count,
        freq="min"
    )

    data = pd.DataFrame({
        "booking_id": np.arange(1, record_count + 1),
        "event_category": event_categories,
        "ticket_price": ticket_prices,
        "tickets_booked": tickets_booked,
        "discount_percent": discounts,
        "booking_amount": np.round(booking_amount, 2),
        "booking_date": booking_dates
    })

    return data
  
