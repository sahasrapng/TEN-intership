import json
from pathlib import Path
import numpy as np
import pandas as pd
BASE_DIR = Path(__file__).resolve().parent
def load_config():
  path = BASE_DIR / "config.json"

    if not path.is_file():
        raise FileNotFoundError("config.json is missing")

    with path.open(encoding="utf-8") as file:
        config = json.load(file)

    size = config.get("dataset_size")
    seed = config.get("random_seed")

    if isinstance(size, bool) or not isinstance(size, int) or size < 20:
        raise ValueError("dataset_size must be an integer of at least 20")

    if isinstance(seed, bool) or not isinstance(seed, int) or seed < 0:
        raise ValueError("random_seed must be a non-negative integer")

    return config


def generate_dataset():
    config = load_config()
    rng = np.random.default_rng(config["random_seed"])
    size = config["dataset_size"]

    # Create three synthetic behaviour patterns.
    group = rng.choice([0, 1, 2], size=size, p=[0.4, 0.35, 0.25])

    appointment_frequency = np.select(
        [group == 0, group == 1, group == 2],
        [
            rng.normal(2, 0.8, size),
            rng.normal(7, 1.5, size),
            rng.normal(14, 2.5, size)
        ]
    )

    waiting_time = np.select(
        [group == 0, group == 1, group == 2],
        [
            rng.normal(15, 4, size),
            rng.normal(30, 7, size),
            rng.normal(45, 10, size)
        ]
    )

    consultation_duration = np.select(
        [group == 0, group == 1, group == 2],
        [
            rng.normal(15, 3, size),
            rng.normal(25, 5, size),
            rng.normal(40, 7, size)
        ]
    )

    missed_appointments = np.select(
        [group == 0, group == 1, group == 2],
        [
            rng.poisson(0.3, size),
            rng.poisson(1.5, size),
            rng.poisson(3, size)
        ]
    )

    data = pd.DataFrame({
        "patient_id": range(1, size + 1),
        "appointment_frequency": appointment_frequency,
        "waiting_time": waiting_time,
        "consultation_duration": consultation_duration,
        "missed_appointments": missed_appointments
    })

    numeric = data.select_dtypes(include="number").columns
    data[numeric] = data[numeric].clip(lower=0)
    data["patient_id"] = range(1, size + 1)

    return data


if __name__ == "__main__":
    data = generate_dataset()
    output = BASE_DIR / load_config()["output_folder"]
    output.mkdir(parents=True, exist_ok=True)
    data.to_csv(output / "appointments.csv", index=False)
    print(f"Generated {len(data)} appointment records.")
