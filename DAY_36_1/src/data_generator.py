from pathlib import Path

import numpy as np
import pandas as pd


CATEGORIES = ["Concert", "Sports", "Theatre", "Comedy", "Festival"]
TICKET_TYPES = ["Regular", "Premium", "VIP"]
PAYMENT_METHODS = ["UPI", "Credit Card", "Debit Card", "Net Banking"]


def generate_sales(record_count=120000, random_seed=42,
                   start_date="2024-01-01", end_date="2026-12-31"):

    if not isinstance(record_count, int) or isinstance(record_count, bool):
        raise ValueError("record_count must be an integer.")

    if record_count < 1:
        raise ValueError("record_count must be positive.")

    start = pd.Timestamp(start_date)
    end = pd.Timestamp(end_date)

    if start > end:
        raise ValueError("Invalid date range.")

    rng = np.random.default_rng(random_seed)

    date_range = (end - start).days + 1
    random_days = rng.integers(0, date_range, record_count)

    dates = start + pd.to_timedelta(random_days, unit="D")

    category = rng.choice(
        CATEGORIES,
        record_count,
        p=[0.30, 0.25, 0.15, 0.15, 0.15]
    )

    ticket_type = rng.choice(
        TICKET_TYPES,
        record_count,
        p=[0.60, 0.30, 0.10]
    )

    base_price = np.select(
        [
            ticket_type == "Regular",
            ticket_type == "Premium",
            ticket_type == "VIP"
        ],
        [500, 1200, 2500]
    )

    quantity = rng.integers(1, 6, record_count)
    discount = rng.choice(
        [0, 5, 10, 15, 20],
        record_count,
        p=[0.35, 0.20, 0.20, 0.15, 0.10]
    )

    gross = base_price * quantity
    revenue = gross * (1 - discount / 100)

    data = pd.DataFrame({
        "booking_id": np.arange(1, record_count + 1),
        "booking_date": dates,
        "event_category": category,
        "ticket_type": ticket_type,
        "quantity": quantity,
        "unit_price": base_price,
        "discount_percent": discount,
        "revenue": revenue.round(2),
        "payment_method": rng.choice(
            PAYMENT_METHODS, record_count
        )
    })

    return data


def save_sales(data, output_file):
    path = Path(output_file)
    path.parent.mkdir(parents=True, exist_ok=True)
    data.to_csv(path, index=False)
    return path
