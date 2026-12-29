
import pandas as pd


def clean_bookings(df, strategy="both"):
    if strategy not in ("ffill", "bfill", "both"):
        raise ValueError("Invalid fill strategy")

    required = {
        "booking_id",
        "event_id",
        "customer_age",
        "ticket_price",
        "tickets",
        "venue_capacity",
        "city",
        "booking_status",
        "event_date"
    }

    if not required.issubset(df.columns):
        raise ValueError("Required columns are missing")

    result = df.copy()

    # Remove rows without a usable booking ID
    result = result.dropna(subset=["booking_id"])

    # Remove duplicate booking IDs
    result = result.drop_duplicates(
        subset=["booking_id"],
        keep="first"
    )

    # Convert numeric fields
    numeric_columns = [
        "customer_age",
        "ticket_price",
        "tickets",
        "venue_capacity",
        "event_id"
    ]

    for column in numeric_columns:
        result[column] = pd.to_numeric(
            result[column], errors="coerce"
        )

    result["event_date"] = pd.to_datetime(
        result["event_date"], errors="coerce"
    )

    # Sort chronologically before filling
    result = result.sort_values(
        "event_date", na_position="last"
    ).reset_index(drop=True)

    fill_columns = [
        "customer_age",
        "ticket_price",
        "tickets",
        "city",
        "booking_status"
    ]

    if strategy in ("ffill", "both"):
        result[fill_columns] = result[fill_columns].ffill()

    if strategy in ("bfill", "both"):
        result[fill_columns] = result[fill_columns].bfill()

    # Fill remaining missing numeric values with median
    for column in numeric_columns:
        if result[column].isna().any():
            median = result[column].median()
            result[column] = result[column].fillna(
                median if pd.notna(median) else 0
            )

    # Fill remaining categorical values
    for column in ["city", "booking_status"]:
        if result[column].isna().any():
            result[column] = result[column].fillna("Unknown")

    return result.reset_index(drop=True)


def detect_outliers(df, column="ticket_price"):
    values = pd.to_numeric(
        df[column], errors="coerce"
    ).dropna()

    if values.empty:
        return {"lower_bound": None, "upper_bound": None,
                "outlier_count": 0}

    q1 = values.quantile(0.25)
    q3 = values.quantile(0.75)
    iqr = q3 - q1

    lower = q1 - 1.5 * iqr
    upper = q3 + 1.5 * iqr

    count = int(((values < lower) | (values > upper)).sum())

    return {
        "lower_bound": float(lower),
        "upper_bound": float(upper),
        "outlier_count": count
    }
