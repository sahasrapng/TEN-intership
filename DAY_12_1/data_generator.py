
import pandas as pd
import numpy as np
from pathlib import Path


def generate_data(output_path="data/hospital_sales.csv"):
    np.random.seed(42)

    departments = [
        "Cardiology",
        "Neurology",
        "Orthopedics",
        "Dermatology",
        "General Medicine"
    ]

    dates = pd.date_range(
        start="2024-01-01",
        end="2025-12-31",
        freq="D"
    )

    data = pd.DataFrame({
        "date": dates,
        "department": np.random.choice(
            departments, len(dates)
        ),
        "appointments": np.random.randint(
            10, 60, len(dates)
        ),
        "revenue": np.random.randint(
            5000, 50000, len(dates)
        )
    })

    data["revenue"] = (
        data["revenue"] + data["appointments"] * 100
    )

    Path(output_path).parent.mkdir(
        parents=True, exist_ok=True
    )

    data.to_csv(output_path, index=False)

    return data


if __name__ == "__main__":
    generate_data()
