
import numpy as np
import pandas as pd


EVENT_TYPES = [
    "Concert", "Sports", "Comedy", "Theatre", "Festival"
]

CITIES = [
    "Hyderabad", "Vizag", "Bangalore", "Chennai", "Mumbai"
]

VENUES = [
    "Arena", "Convention Centre", "Stadium",
    "Auditorium", "Open Grounds"
]


def generate_bookings(record_count, random_seed=42, start_id=1):
    if isinstance(record_count, bool) or not isinstance(record_count, int):
        raise ValueError("record_count must be an integer")

    if record_count < 0:
        raise ValueError("record_count cannot be negative")

    if record_count == 0:
        return pd.DataFrame(columns=[
            "booking_id", "event_name", "event_type", "city",
            "venue", "ticket_price", "tickets_sold",
            "booking_date", "revenue", "record_origin"
        ])

    rng = np.random.default_rng(random_seed)

    event_type = rng.choice(EVENT_TYPES, record_count)
    city = rng.choice(CITIES, record_count)
    venue = rng.choice(VENUES, record_count)

    ticket_price = np.round(
        rng.uniform(200, 8000, record_count), 2
    )
    tickets_sold = rng.integers(1, 6, record_count)

    revenue = np.round(ticket_price * tickets_sold, 2)

    booking_date = (
        pd.Timestamp("2025-01-01")
        + pd.to_timedelta(
            rng.integers(0, 365, record_count),
            unit="D"
        )
    )

    return pd.DataFrame({
        "booking_id": np.arange(
            start_id, start_id + record_count
        ),
        "event_name": [
            f"{event_type[i]} Event {i + start_id}"
            for i in range(record_count)
        ],
        "event_type": event_type,
        "city": city,
        "venue": venue,
        "ticket_price": ticket_price,
        "tickets_sold": tickets_sold,
        "booking_date": booking_date,
        "revenue": revenue,
        "record_origin": "synthetic"
    })
