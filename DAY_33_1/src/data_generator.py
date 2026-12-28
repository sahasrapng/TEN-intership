
import numpy as np
import pandas as pd


EVENT_TYPES = [
    "Music Concert",
    "Sports",
    "Comedy Show",
    "Theatre",
    "Festival",
    "Workshop",
    "Exhibition",
    "Conference",
]

EVENT_NAMES = [
    "Summer Music Fest",
    "Champions Cup",
    "Comedy Nights",
    "Theatre Festival",
    "City Food Carnival",
    "Tech Innovation Summit",
    "Art and Culture Expo",
    "Live Entertainment Show",
]

CITIES = [
    "Hyderabad",
    "Bangalore",
    "Chennai",
    "Mumbai",
    "Delhi",
    "Pune",
    "Kolkata",
    "Visakhapatnam",
]

VENUES = [
    "City Arena",
    "Grand Convention Center",
    "Open Air Stadium",
    "Music Hall",
    "Central Auditorium",
    "Exhibition Ground",
    "Sports Complex",
    "Cultural Center",
]


def generate_bookings(record_count, random_seed=42, start_id=1):
    """Generate reproducible synthetic event ticket bookings."""

    if isinstance(record_count, bool) or not isinstance(record_count, int):
        raise ValueError("record_count must be an integer")

    if record_count <= 0:
        raise ValueError("record_count must be positive")

    if isinstance(random_seed, bool) or not isinstance(random_seed, int):
        raise ValueError("random_seed must be an integer")

    if isinstance(start_id, bool) or not isinstance(start_id, int):
        raise ValueError("start_id must be an integer")

    if start_id <= 0:
        raise ValueError("start_id must be positive")

    rng = np.random.default_rng(random_seed)

    event_types = rng.choice(EVENT_TYPES, size=record_count)
    event_names = rng.choice(EVENT_NAMES, size=record_count)
    cities = rng.choice(CITIES, size=record_count)
    venues = rng.choice(VENUES, size=record_count)

    ticket_prices = rng.integers(
        200, 5001, size=record_count
    ).astype(float)

    tickets_sold = rng.integers(
        1, 501, size=record_count
    )

    booking_dates = (
        pd.Timestamp("2025-01-01")
        + pd.to_timedelta(
            rng.integers(0, 365, size=record_count),
            unit="D",
        )
    )

    revenue = np.round(ticket_prices * tickets_sold, 2)

    return pd.DataFrame({
        "booking_id": np.arange(
            start_id,
            start_id + record_count,
            dtype=np.int64,
        ),
        "event_name": event_names,
        "event_type": event_types,
        "city": cities,
        "venue": venues,
        "ticket_price": ticket_prices,
        "tickets_sold": tickets_sold,
        "booking_date": booking_dates,
        "revenue": revenue,
        "record_origin": "synthetic",
    })
