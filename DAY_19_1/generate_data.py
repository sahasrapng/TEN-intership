import json
from pathlib import Path
import numpy as np
import pandas as pd
BASE_DIR = Path(__file__).resolve().parent


def load_config():
    path = BASE_DIR / "config.json"

    if not path.exists():
        raise FileNotFoundError("config.json not found.")

    with path.open("r", encoding="utf-8") as file:
        config = json.load(file)

    count = config.get("record_count")
    test_size = config.get("test_size")

    if not isinstance(count, int) or isinstance(count, bool) or count < 100:
        raise ValueError("record_count must be an integer of at least 100.")

    if (
        not isinstance(test_size, (int, float))
        or isinstance(test_size, bool)
        or not 0.1 <= test_size <= 0.4
    ):
        raise ValueError("test_size must be between 0.1 and 0.4.")

    return config


def generate_data(config):
    count = config["record_count"]
    rng = np.random.default_rng(config["random_seed"])

    dates = pd.to_datetime("2025-01-01") + pd.to_timedelta(
        rng.integers(0, 365, count), unit="D"
    )

    distance = rng.uniform(1, 25, count).round(2)
    order_value = rng.uniform(100, 2500, count).round(2)
    item_count = rng.integers(1, 12, count)
    prep_time = rng.uniform(5, 35, count).round(2)
    traffic_level = rng.integers(1, 6, count)
    zone_code = rng.integers(1, 5, count)
    weather_code = rng.integers(0, 4, count)

    weekend = (pd.Series(dates).dt.dayofweek >= 5).to_numpy()

    # Synthetic target contains nonlinear effects and interactions.
    # These are deliberately recoverable through engineered features.
    delivery_time = (
        10
        + 1.8 * distance
        + 0.055 * (distance ** 2)
        + 0.9 * prep_time
        + 1.7 * (prep_time * traffic_level)
        + 0.018 * (order_value / item_count)
        + 2.5 * weekend.astype(int)
        + 1.4 * zone_code
        + 2.0 * weather_code
        + rng.normal(0, 3, count)
    )

    data = pd.DataFrame({
        "order_id": np.arange(1, count + 1),
        "order_date": pd.to_datetime(dates).strftime("%Y-%m-%d"),
        "distance_km": distance,
        "order_value": order_value,
        "item_count": item_count,
        "prep_time": prep_time,
        "traffic_level": traffic_level,
        "zone_code": zone_code,
        "weather_code": weather_code,
        "delivery_time": delivery_time.round(2)
    })

    return data


def save_data(data, config):
    path = BASE_DIR / config["input_file"]
    path.parent.mkdir(parents=True, exist_ok=True)
    data.to_csv(path, index=False)
    return path


if __name__ == "__main__":
    config = load_config()
    data = generate_data(config)
    path = save_data(data, config)

    print(f"Generated {len(data):,} records.")
    print(f"Saved dataset: {path.relative_to(BASE_DIR)}")
