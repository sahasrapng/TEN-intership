import numpy as np
from sklearn.linear_model import LinearRegression
from sklearn.model_selection import train_test_split
from sklearn.metrics import r2_score, mean_absolute_error
from feature_engineering import (
    create_features,
    BASELINE_FEATURES,
    ENGINEERED_FEATURES
)
TARGET = "delivery_time"
def train_and_compare(
    data,
    test_size=0.2,
    random_seed=42,
    featured_data=None
):
    if not isinstance(test_size, (int, float)) or isinstance(test_size, bool):
        raise ValueError("test_size must be a number.")

    if not 0.1 <= test_size <= 0.4:
        raise ValueError("test_size must be between 0.1 and 0.4.")

    if featured_data is None:
        featured_data = create_features(data)

    if len(featured_data) != len(data):
        raise ValueError("Featured data must match original data length.")

    if TARGET not in featured_data.columns:
        raise ValueError("Target column is missing.")

    baseline_x = featured_data[BASELINE_FEATURES]
    engineered_x = featured_data[ENGINEERED_FEATURES]
    y = featured_data[TARGET]

    indices = np.arange(len(data))

    train_indices, test_indices = train_test_split(
        indices,
        test_size=test_size,
        random_state=random_seed
    )

    y_train = y.iloc[train_indices]
    y_test = y.iloc[test_indices]

    results = {}

    models = {
        "baseline": baseline_x,
        "engineered": engineered_x
    }

    for name, features in models.items():
        x_train = features.iloc[train_indices]
        x_test = features.iloc[test_indices]

        model = LinearRegression()
        model.fit(x_train, y_train)

        predictions = model.predict(x_test)

        results[name] = {
            "r2": float(r2_score(y_test, predictions)),
            "mae": float(mean_absolute_error(y_test, predictions)),
            "feature_count": len(features.columns)
        }

    results["r2_improvement"] = (
        results["engineered"]["r2"]
        - results["baseline"]["r2"]
    )

    results["improvement_percentage_points"] = (
        results["r2_improvement"] * 100
    )

    return results
