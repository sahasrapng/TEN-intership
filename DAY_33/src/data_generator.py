
import numpy as np
import pandas as pd


EVENT_TYPES = ["Concert", "Sports", "Comedy", "Theatre", "Festival"]
CITIES = ["Hyderabad", "Vizag", "Bangalore", "Chennai", "Mumbai"]
CHANNELS = ["Website", "Mobile App", "Partner"]
PAYMENTS = ["UPI", "Card", "Net Banking", "Wallet"]


def generate_bookings(record_count, random_seed=42):
    if isinstance(record_count, bool) or not isinstance(record_count, int):
        raise ValueError("record_count must be an integer")

    if record_count <= 0:
        raise ValueError("record_count must be positive")

    rng = np.random.default_rng(random_seed)

    event_type = rng.choice(EVENT_TYPES, record_count)
    city = rng.choice(CITIES, record_count)
    channel = rng.choice(CHANNELS, record_count)
    payment = rng.choice(PAYMENTS, record_count)

    ticket_price = np.round(
        rng.normal(1500, 650, record_count).clip(200, 8000), 2
    )
    tickets = rng.integers(1, 6, record_count)
    days_before_event = rng.integers(0, 91, record_count)
    customer_age = rng.integers(18, 66, record_count)
    previous_bookings = rng.poisson(3, record_count)
    discount_percent = rng.choice(
        [0, 5, 10, 15, 20, 25],
        record_count,
        p=[0.35, 0.15, 0.20, 0.12, 0.12, 0.06]
    )

    total_amount = np.round(
        ticket_price * tickets * (1 - discount_percent / 100), 2
    )

    event_effect = np.select(
        [
            event_type == "Concert",
            event_type == "Sports",
            event_type == "Comedy",
            event_type == "Theatre",
            event_type == "Festival"
        ],
        [0.35, 0.20, 0.05, 0.10, 0.25]
    )

    channel_effect = np.select(
        [
            channel == "Mobile App",
            channel == "Website",
            channel == "Partner"
        ],
        [0.25, 0.15, 0.05]
    )

    logit = (
        -0.8
        + event_effect
        + channel_effect
        + 0.12 * previous_bookings
        + 0.015 * discount_percent
        - 0.008 * days_before_event
        - 0.00008 * total_amount
    )

    probability = 1 / (1 + np.exp(-logit))
    booking_completed = rng.binomial(1, probability)

    booking_date = (
        pd.Timestamp("2026-01-01")
        + pd.to_timedelta(
            rng.integers(0, 365, record_count), unit="D"
        )
    )

    return pd.DataFrame({
        "booking_id": np.arange(1, record_count + 1),
        "event_type": event_type,
        "city": city,
        "booking_channel": channel,
        "payment_method": payment,
        "ticket_price": ticket_price,
        "tickets": tickets,
        "days_before_event": days_before_event,
        "customer_age": customer_age,
        "previous_bookings": previous_bookings,
        "discount_percent": discount_percent,
        "total_amount": total_amount,
        "booking_date": booking_date,
        "booking_completed": booking_completed
    })
