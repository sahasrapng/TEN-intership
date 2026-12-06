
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
    groups = config.get("groups")

    if isinstance(size, bool) or not isinstance(size, int) or size <= 0:
        raise ValueError("dataset_size must be a positive integer")

    if isinstance(seed, bool) or not isinstance(seed, int) or seed < 0:
        raise ValueError("random_seed must be a non-negative integer")

    if not isinstance(groups, list) or len(groups) < 2:
        raise ValueError("At least two departments are required")

    if any(not isinstance(group, str) or not group.strip() for group in groups):
        raise ValueError("Every department must be a non-empty string")

    if len(set(groups)) != len(groups):
        raise ValueError("Department names must be unique")

    return config


def generate_dataset():
    config = load_config()

    rng = np.random.default_rng(config["random_seed"])
    size = config["dataset_size"]
    groups = config["groups"]

    departments = rng.choice(groups, size=size)

    wait_times = []
    satisfaction_scores = []

    for department in departments:
        department_index = groups.index(department)

        # Exponential distribution creates right-skewed wait times.
        wait_time = rng.exponential(
            scale=15 + department_index * 5
        )

        wait_times.append(round(float(wait_time), 2))

        satisfaction = rng.normal(
            loc=9 - department_index * 0.5,
            scale=1.2
        )

        satisfaction_scores.append(
            round(float(np.clip(satisfaction, 1, 10)), 2)
        )

    data = pd.DataFrame({
        "appointment_id": range(1, size + 1),
        "department": departments,
        "wait_time_minutes": wait_times,
        "satisfaction_score": satisfaction_scores
    })

    output_folder = config.get("output_folder", "results")

    if (
        not isinstance(output_folder, str)
        or not output_folder.strip()
        or Path(output_folder).is_absolute()
    ):
        raise ValueError("output_folder must be a safe relative path")

    output_path = (BASE_DIR / output_folder).resolve()

    if not output_path.is_relative_to(BASE_DIR):
        raise ValueError("Output folder cannot be outside the project")

    output_path.mkdir(parents=True, exist_ok=True)

    csv_path = output_path / "appointments.csv"
    data.to_csv(csv_path, index=False)

    print(f"Dataset generated: {len(data):,} appointments")
    print(f"Saved to: {csv_path.relative_to(BASE_DIR)}")

    return data


if __name__ == "__main__":
    generate_dataset()
