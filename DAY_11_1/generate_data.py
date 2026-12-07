
import json
from pathlib import Path

import numpy as np
import pandas as pd


BASE_DIR = Path(__file__).resolve().parent


def load_config():
    config_path = BASE_DIR / "config.json"

    if not config_path.is_file():
        raise FileNotFoundError("config.json is missing")

    with config_path.open("r", encoding="utf-8") as file:
        config = json.load(file)

    size = config.get("dataset_size")
    seed = config.get("random_seed")
    test_size = config.get("test_size")

    if isinstance(size, bool) or not isinstance(size, int) or size < 100:
        raise ValueError("dataset_size must be an integer of at least 100")

    if isinstance(seed, bool) or not isinstance(seed, int) or seed < 0:
        raise ValueError("random_seed must be a non-negative integer")

    if (
        isinstance(test_size, bool)
        or not isinstance(test_size, (int, float))
        or not 0 < test_size < 1
    ):
        raise ValueError("test_size must be between 0 and 1")

    date_start = config.get("date_start")

    if not isinstance(date_start, str):
        raise ValueError("date_start must be a date string")

    try:
        pd.Timestamp(date_start)
    except (ValueError, TypeError):
        raise ValueError("date_start is not a valid date")

    return config


def generate_dataset():
    config = load_config()

    rng = np.random.default_rng(config["random_seed"])
    size = config["dataset_size"]

    appointment_dates = pd.date_range(
        start=config["date_start"],
        periods=size,
        freq="D"
    )

    waiting_time = rng.gamma(
        shape=2.5,
        scale=10,
        size=size
    )

    consultation_time = rng.normal(
        loc=25,
        scale=5,
        size=size
    ).clip(5, 60)

    doctor_experience = rng.integers(1, 31, size=size)

    appointment_type = rng.choice(
        ["Routine", "Emergency", "Follow-up"],
        size=size
    )

    department = rng.choice(
        ["Cardiology", "Neurology", "Dermatology"],
        size=size
    )

    # Synthetic satisfaction target with relationships
    # to waiting time, consultation time and experience.
    noise = rng.normal(0, 0.7, size=size)

    satisfaction = (
        9
        - 0.045 * waiting_time
        + 0.025 * consultation_time
        + 0.035 * doctor_experience
        + noise
    ).clip(1, 10)

    data = pd.DataFrame({
        "appointment_id": range(1, size + 1),
        "appointment_date": appointment_dates,
        "waiting_time": waiting_time.round(2),
        "consultation_time": consultation_time.round(2),
        "doctor_experience": doctor_experience,
        "appointment_type": appointment_type,
        "department": department,
        "patient_satisfaction": satisfaction.round(2)
    })

    output_folder = config["output_folder"]

    if (
        not isinstance(output_folder, str)
        or not output_folder.strip()
        or Path(output_folder).is_absolute()
    ):
        raise ValueError("Invalid output folder")

    output_path = (BASE_DIR / output_folder).resolve()

    if not output_path.is_relative_to(BASE_DIR):
        raise ValueError("Output folder must remain inside the project")

    output_path.mkdir(parents=True, exist_ok=True)

    data.to_csv(output_path / "appointments.csv", index=False)

    print(f"Generated {len(data):,} hospital appointments.")

    return data


if __name__ == "__main__":
    generate_dataset()
