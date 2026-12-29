
import pandas as pd

from src.statistics import calculate_statistics, dataset_quality


def test_standard_deviation():
    df = pd.DataFrame({
        "customer_age": [10, 20, 30],
        "ticket_price": [100, 200, 300],
        "tickets": [1, 2, 3],
        "venue_capacity": [1000, 2000, 3000]
    })

    result = calculate_statistics(df)

    assert result["customer_age"]["mean"] == 20
    assert result["customer_age"]["std_deviation"] > 0


def test_quality_report():
    df = pd.DataFrame({
        "booking_id": [1, 2, 2],
        "value": [10, None, 30]
    })

    result = dataset_quality(df)

    assert result["total_records"] == 3
    assert result["missing_values"] == 1
    assert result["duplicate_booking_ids"] == 1


def test_empty_statistics():
    df = pd.DataFrame({
        "customer_age": [None],
        "ticket_price": [None],
        "tickets": [None],
        "venue_capacity": [None]
    })

    result = calculate_statistics(df)
    assert result["ticket_price"]["mean"] is None
