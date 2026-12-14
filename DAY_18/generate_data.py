import numpy as np
import pandas as pd

from config import INPUT_FILE, RECORD_COUNT, RANDOM_SEED


def generate_dataset():
    np.random.seed(RANDOM_SEED)

    data = {
        "order_id": range(1, RECORD_COUNT + 1),
        "delivery_time_min": np.random.normal(35, 12, RECORD_COUNT),
        "distance_km": np.random.uniform(1, 20, RECORD_COUNT),
        "order_value": np.random.normal(450, 150, RECORD_COUNT),
        "customer_rating": np.random.uniform(1, 5, RECORD_COUNT),
        "restaurant_prep_min": np.random.normal(18, 6, RECORD_COUNT),
        "traffic_level": np.random.choice(
            ["Low", "Medium", "High"], RECORD_COUNT
        )
    }

    df = pd.DataFrame(data)

    # Introduce missing values
    for column in [
        "delivery_time_min",
        "distance_km",
        "order_value",
        "customer_rating",
        "restaurant_prep_min",
        "traffic_level"
    ]:
        missing_indices = df.sample(
            frac=0.08,
            random_state=RANDOM_SEED
        ).index

        df.loc[missing_indices, column] = np.nan

    # Introduce extreme values
    df.loc[10:20, "delivery_time_min"] = 200
    df.loc[30:35, "order_value"] = 5000
    df.loc[40:45, "distance_km"] = 100

    # Introduce invalid values for cleaning
    df.loc[50:55, "delivery_time_min"] = -10
    df.loc[60:65, "customer_rating"] = 8

    INPUT_FILE.parent.mkdir(parents=True, exist_ok=True)
    df.to_csv(INPUT_FILE, index=False)

    print(f"Generated {len(df)} dirty records.")
    print(f"Saved dataset: {INPUT_FILE}")


if __name__ == "__main__":
    generate_dataset()
