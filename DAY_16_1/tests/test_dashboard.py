import pytest
from data_generator import generate_sales
from dashboard_utils import filter_sales
def test_date_filter():
    df = generate_sales(500)

    result = filter_sales(
        df,
        start_date="2024-01-01",
        end_date="2024-12-31"
    )

    assert (
        result["transaction_date"].dt.year == 2024
    ).all()


def test_region_filter():
    df = generate_sales(500)

    region = [df["region"].iloc[0]]

    result = filter_sales(
        df,
        regions=region
    )

    assert result["region"].isin(region).all()


def test_combined_filters():
    df = generate_sales(500)

    category = [df["category"].iloc[0]]
    region = [df["region"].iloc[0]]

    result = filter_sales(
        df,
        categories=category,
        regions=region
    )

    assert result["category"].isin(category).all()
    assert result["region"].isin(region).all()


def test_invalid_date_order():
    df = generate_sales(100)

    with pytest.raises(ValueError):
        filter_sales(
            df,
            start_date="2025-01-01",
            end_date="2024-01-01"
        )
