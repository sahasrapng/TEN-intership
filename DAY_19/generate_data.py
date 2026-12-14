import json
import time
from pathlib import Path
import numpy as np
import pandas as pd
BASE_DIR = Path(__file__).resolve().parent
def load_config():
    config_path = BASE_DIR / "config.json"
    if not config_path.exists():
        raise FileNotFoundError("config.json was not found.")
    with config_path.open("r", encoding="utf-8") as file:
        config = json.load(file)
    count = config.get("record_count")
    if not isinstance(count, int) or isinstance(count, bool) or count <= 0:
        raise ValueError("record_count must be a positive integer.")
    return config
def generate_data(config):
    count = config["record_count"]
    rng = np.random.default_rng(config["random_seed"])
    zones = ["North", "South", "East", "West"]
    zone = rng.choice(zones, count)
    distance = np.round(rng.uniform(1, 20, count), 2)
    order_value = np.round(rng.gamma(3, 180, count), 2)
    zone_delay = {
        "North": 4,
        "South": 7,
        "East": 2,
        "West": 5
    }
    delay = np.array([zone_delay[z] for z in zone])
    delivery_time = (
        15
        + distance * 2.1
        + delay
        + rng.normal(0, 5, count)
    )
    delivery_time = np.maximum(delivery_time, 5)
    delivery_time = np.round(delivery_time, 2)
    restaurant_rating = np.round(
        np.clip(rng.normal(4.0, 0.6, count), 1, 5), 1
    )
    payment_method = rng.choice(
        ["UPI", "Card", "Cash", "Wallet"], count
    )
    data = pd.DataFrame({
        "order_id": np.arange(1, count + 1),
        "delivery_zone": zone,
        "distance_km": distance,
        "order_value": order_value,
        "delivery_time": delivery_time,
        "restaurant_rating": restaurant_rating,
        "payment_method": payment_method
    })
    return data
def save_data(data, config):
    output_path = BASE_DIR / config["input_file"]
    output_path.parent.mkdir(parents=True, exist_ok=True)
    data.to_csv(output_path, index=False)
    return output_path
def main():
    start = time.perf_counter()
    config = load_config()
    data = generate_data(config)
    path = save_data(data, config)
    elapsed = time.perf_counter() - start
    print(f"Generated {len(data):,} records.")
    print(f"Dataset saved to: {path.relative_to(BASE_DIR)}")
    print(f"Generation time: {elapsed:.4f} seconds")
if __name__ == "__main__":
    main()
