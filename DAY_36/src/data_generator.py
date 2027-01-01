import numpy as np
import pandas as pd


def generate_customers(record_count=120000, random_seed=42):
    if not isinstance(record_count, int) or record_count < 100:
        raise ValueError("record_count must be an integer of at least 100.")

    rng = np.random.default_rng(random_seed)

    # Simulated customer groups:
    # 0 = occasional, 1 = regular, 2 = premium
    group = rng.choice(
        [0, 1, 2],
        size=record_count,
        p=[0.50, 0.35, 0.15]
    )

    recency = np.empty(record_count)
    bookings = np.empty(record_count)
    tickets = np.empty(record_count)
    spending = np.empty(record_count)
    weekend_ratio = np.empty(record_count)
    discount_ratio = np.empty(record_count)
    event_diversity = np.empty(record_count)

    profiles = {
        0: {
            "recency": (180, 90),
            "bookings": (2, 1.5),
            "tickets": (1.8, 0.7),
            "spending": (900, 250),
            "weekend": (0.35, 0.15),
            "discount": (0.65, 0.15),
            "diversity": (2, 1)
        },
        1: {
            "recency": (75, 40),
            "bookings": (8, 3),
            "tickets": (2.5, 0.8),
            "spending": (2200, 500),
            "weekend": (0.55, 0.15),
            "discount": (0.35, 0.15),
            "diversity": (5, 2)
        },
        2: {
            "recency": (20, 15),
            "bookings": (18, 5),
            "tickets": (3.5, 1),
            "spending": (5500, 1000),
            "weekend": (0.70, 0.12),
            "discount": (0.15, 0.10),
            "diversity": (9, 2)
        }
    }

    for cluster, profile in profiles.items():
        mask = group == cluster
        count = int(mask.sum())

        recency[mask] = rng.normal(*profile["recency"], count)
        bookings[mask] = rng.normal(*profile["bookings"], count)
        tickets[mask] = rng.normal(*profile["tickets"], count)
        spending[mask] = rng.normal(*profile["spending"], count)
        weekend_ratio[mask] = rng.normal(*profile["weekend"], count)
        discount_ratio[mask] = rng.normal(*profile["discount"], count)
        event_diversity[mask] = rng.normal(*profile["diversity"], count)

    data = pd.DataFrame({
        "customer_id": np.arange(1, record_count + 1),
        "recency_days": np.clip(recency, 1, 365),
        "bookings_count": np.clip(bookings, 1, 50),
        "average_tickets": np.clip(tickets, 1, 10),
        "average_spending": np.clip(spending, 100, 15000),
        "weekend_booking_ratio": np.clip(weekend_ratio, 0, 1),
        "discount_usage_ratio": np.clip(discount_ratio, 0, 1),
        "event_diversity": np.clip(event_diversity, 1, 20)
    })

    return data
