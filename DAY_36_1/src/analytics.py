import pandas as pd


REQUIRED_COLUMNS = {
    "booking_id",
    "booking_date",
    "event_category",
    "ticket_type",
    "quantity",
    "unit_price",
    "discount_percent",
    "revenue",
    "payment_method"
}


def validate_sales(data):
    if not isinstance(data, pd.DataFrame):
        raise TypeError("Sales data must be a pandas DataFrame.")

    if data.empty:
        raise ValueError("Sales dataset cannot be empty.")

    missing = REQUIRED_COLUMNS - set(data.columns)

    if missing:
        raise ValueError(f"Missing columns: {sorted(missing)}")

    numeric_columns = [
        "quantity",
        "unit_price",
        "discount_percent",
        "revenue"
    ]

    for column in numeric_columns:
        if not pd.api.types.is_numeric_dtype(data[column]):
            raise ValueError(f"{column} must be numeric.")

        if data[column].isna().any():
            raise ValueError(f"{column} contains missing values.")

        if not data[column].map(lambda x: pd.notna(x) and abs(x) != float("inf")).all():
            raise ValueError(f"{column} contains non-finite values.")

    if (data["quantity"] <= 0).any():
        raise ValueError("Ticket quantity must be positive.")

    if (data["unit_price"] < 0).any() or (data["revenue"] < 0).any():
        raise ValueError("Prices and revenue cannot be negative.")

    if not data["discount_percent"].between(0, 100).all():
        raise ValueError("Discount must be between 0 and 100.")

    if data["booking_id"].duplicated().any():
        raise ValueError("Booking IDs must be unique.")

    dates = pd.to_datetime(data["booking_date"], errors="coerce")

    if dates.isna().any():
        raise ValueError("Booking dates contain invalid values.")

    return True


def prepare_sales(data):
    validate_sales(data)

    result = data.copy()
    result["booking_date"] = pd.to_datetime(result["booking_date"])
    result["month"] = result["booking_date"].dt.to_period("M").astype(str)
    result["weekday"] = result["booking_date"].dt.day_name()
    result["year"] = result["booking_date"].dt.year

    return result


def calculate_kpis(data):
    validate_sales(data)

    return {
        "total_revenue": round(float(data["revenue"].sum()), 2),
        "total_bookings": int(len(data)),
        "tickets_sold": int(data["quantity"].sum()),
        "average_booking_value": round(float(data["revenue"].mean()), 2)
    }


def monthly_sales(data):
    prepared = prepare_sales(data)

    return (
        prepared.groupby("month", as_index=False)
        .agg(
            revenue=("revenue", "sum"),
            bookings=("booking_id", "count")
        )
        .sort_values("month")
    )


def category_sales(data):
    validate_sales(data)

    return (
        data.groupby("event_category", as_index=False)
        .agg(
            revenue=("revenue", "sum"),
            bookings=("booking_id", "count"),
            tickets=("quantity", "sum")
        )
        .sort_values("revenue", ascending=False)
    )


def daily_sales(data):
    prepared = prepare_sales(data)

    return (
        prepared.groupby("booking_date", as_index=False)
        .agg(revenue=("revenue", "sum"))
        .sort_values("booking_date")
    )
