
from pathlib import Path

import matplotlib
matplotlib.use("Agg")

import matplotlib.pyplot as plt
import pandas as pd


BASE_DIR = Path(__file__).resolve().parent


def create_scatter_plot(data):
    required_columns = [
        "wait_time_minutes",
        "satisfaction_score"
    ]

    if not isinstance(data, pd.DataFrame):
        raise TypeError("Input must be a pandas DataFrame")

    if not all(column in data.columns for column in required_columns):
        raise ValueError("Required columns are missing")

    if data.empty:
        raise ValueError("Dataset cannot be empty")

    if data[required_columns].isnull().any().any():
        raise ValueError("Dataset contains missing values")

    output_folder = BASE_DIR / "results"
    output_folder.mkdir(exist_ok=True)

    plt.figure(figsize=(9, 6))

    plt.scatter(
        data["wait_time_minutes"],
        data["satisfaction_score"],
        alpha=0.5
    )

    plt.title("Appointment Waiting Time vs Patient Satisfaction")
    plt.xlabel("Waiting Time (Minutes)")
    plt.ylabel("Satisfaction Score")
    plt.grid(True, alpha=0.3)

    output_file = output_folder / "scatter_trend.png"

    plt.savefig(output_file, dpi=150, bbox_inches="tight")
    plt.close()

    print(f"Scatter plot saved: {output_file.name}")


if __name__ == "__main__":
    from generate_data import generate_dataset

    dataset = generate_dataset()
    create_scatter_plot(dataset)
