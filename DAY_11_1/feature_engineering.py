import pandas as pd
def engineer_features(data):
    required_columns = {
        "appointment_date",
        "waiting_time",
        "consultation_time",
        "doctor_experience"
    }

    if not isinstance(data, pd.DataFrame):
        raise TypeError("Input must be a pandas DataFrame")

    missing = required_columns - set(data.columns)

    if missing:
        raise ValueError(f"Missing columns: {sorted(missing)}")

    if data.empty:
        raise ValueError("Dataset cannot be empty")

    result = data.copy()

    numeric_columns = [
        "waiting_time",
        "consultation_time",
        "doctor_experience"
    ]

    for column in numeric_columns:
        result[column] = pd.to_numeric(
            result[column],
            errors="raise"
        )

        if result[column].isna().any():
            raise ValueError(f"{column} contains missing values")

        if not result[column].map(
            lambda value: pd.notna(value) and abs(value) != float("inf")
        ).all():
            raise ValueError(f"{column} contains invalid values")

    if (result["consultation_time"] <= 0).any():
        raise ValueError("Consultation time must be positive")

    if (result["waiting_time"] < 0).any():
        raise ValueError("Waiting time cannot be negative")

    if (result["doctor_experience"] < 0).any():
        raise ValueError("Doctor experience cannot be negative")

    dates = pd.to_datetime(result["appointment_date"], errors="raise")

    # Ratio-based helper variable
    result["wait_consult_ratio"] = (
        result["waiting_time"] / result["consultation_time"]
    )

    # Date-based helper variables
    result["appointment_month"] = dates.dt.month
    result["appointment_weekday"] = dates.dt.dayofweek
    result["is_weekend"] = (
        dates.dt.dayofweek >= 5
    ).astype(int)

    # Component-based helper variables
    result["total_service_time"] = (
        result["waiting_time"] + result["consultation_time"]
    )

    result["experience_squared"] = (
        result["doctor_experience"] ** 2
    )

    return result
