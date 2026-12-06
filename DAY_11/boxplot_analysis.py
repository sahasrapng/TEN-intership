
from pathlib import Path

import matplotlib
matplotlib.use("Agg")

import matplotlib.pyplot as plt
import pandas as pd


BASE_DIR = Path(__file__).resolve().parent


def create_boxplots(data):
    required_columns = [
        "department",
        "wait_time_minutes"
    ]

    if not isinstance(data, pd.DataFrame):
        raise TypeError("Input must be a pandas DataFrame")

    if not all(column in data.columns for column in required_columns):
        raise ValueError("Required columns are missing")

    if data.empty:
        raise ValueError("Dataset cannot be empty")

    if data[required_columns].isnull().any().any():
        raise ValueError("Dataset contains missing values")

    if (data["wait_time_minutes"] < 0).any():
        raise ValueError("Waiting time cannot be negative")

    output_folder = BASE_DIR / "results"
    output_folder.mkdir(exist_ok=True)

    plt.figure(figsize=(10, 6))

    data.boxplot(
        column="wait_time_minutes",
        by="department",
        grid=False
    )

    plt.title("Waiting Time Distribution by Department")
    plt.suptitle("")
    plt.xlabel("Hospital Department")
    plt.ylabel("Waiting Time (Minutes)")
    plt.xticks(rotation=15)

    output_file = output_folder / "department_boxplots.png"

    plt.savefig(output_file, dpi=150, bbox_inches="tight")
    plt.close()

    print(f"Boxplot saved: {output_file.name}")

    # Calculate skewness for each department.
    print("\nWAITING TIME SKEWNESS")

    for department, group in data.groupby("department"):
        skewness = group["wait_time_minutes"].skew()

        print(f"{department}: {skewness:.3f}")

        if skewness > 0:
            print("Right-skewed distribution")
        elif skewness < 0:
            print("Left-skewed distribution")
        else:
            print("Approximately symmetric distribution")


if __name__ == "__main__":
    from generate_data import generate_dataset

    dataset = generate_dataset()
    create_boxplots(dataset)
