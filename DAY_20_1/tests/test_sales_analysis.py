
import numpy as np
import pandas as pd
import pytest

from data_generator import generate_sales_data

from sales_analysis import (
    validate_sales_data,
    prepare_sales_data,
    calculate_kpis,
    get_daily_sales,
    get_monthly_sales,
    get_category_sales,
    get_city_sales,
    get_top_products,
    measure_processing_time
)


@pytest.fixture
def sample_data():
    return generate_sales_data(200)


def test_generate_40000_records():
    df = generate_sales_data(40000)

    assert len(df) == 40000
    assert df["order_id"].is_unique


def test_generate_invalid_record_count():
    with pytest.raises(ValueError):
        generate_sales_data(0)


def test_validate_sales_data(sample_data):
    assert validate_sales_data(sample_data) is True


def test_empty_dataset():
    with pytest.raises(ValueError):
        validate_sales_data(pd.DataFrame())


def test_missing_column(sample_data):
    sample_data = sample_data.drop(columns=["city"])

    with pytest.raises(ValueError):
        validate_sales_data(sample_data)


def test_duplicate_order_id(sample_data):
    sample_data.loc[1, "order_id"] = sample_data.loc[0, "order_id"]

    with pytest.raises(ValueError):
        validate_sales_data(sample_data)


def test_negative_quantity(sample_data):
    sample_data.loc[0, "quantity"] = -5

    with pytest.raises(ValueError):
        validate_sales_data(sample_data)


def test_invalid_discount(sample_data):
    sample_data.loc[0, "discount"] = 1.5

    with pytest.raises(ValueError):
        validate_sales_data(sample_data)


def test_missing_numeric_value(sample_data):
    sample_data.loc[0, "unit_price"] = np.nan

    with pytest.raises(ValueError):
        validate_sales_data(sample_data)


def test_infinite_numeric_value(sample_data):
    sample_data.loc[0, "final_amount"] = np.inf

    with pytest.raises(ValueError):
        validate_sales_data(sample_data)


def test_invalid_date(sample_data):
    sample_data["order_date"] = sample_data["order_date"].astype(object)
    sample_data.loc[0, "order_date"] = "invalid-date"

    with pytest.raises(ValueError):
        validate_sales_data(sample_data)


def test_invalid_status(sample_data):
    sample_data.loc[0, "status"] = "Unknown"

    with pytest.raises(ValueError):
        validate_sales_data(sample_data)


def test_prepare_sales_data(sample_data):
    prepared = prepare_sales_data(sample_data)

    assert "month" in prepared.columns
    assert "day" in prepared.columns
    assert "revenue" in prepared.columns
    assert "successful_order" in prepared.columns


def test_cancelled_orders_have_zero_revenue(sample_data):
    prepared = prepare_sales_data(sample_data)

    cancelled = prepared[prepared["status"] == "Cancelled"]

    assert (cancelled["revenue"] == 0).all()


def test_kpi_calculation(sample_data):
    prepared = prepare_sales_data(sample_data)

    kpis = calculate_kpis(prepared)

    assert kpis["total_orders"] == 200
    assert kpis["delivered_orders"] >= 0
    assert kpis["total_revenue"] >= 0
    assert kpis["average_order_value"] >= 0


def test_daily_sales(sample_data):
    prepared = prepare_sales_data(sample_data)

    daily = get_daily_sales(prepared)

    assert not daily.empty
    assert "revenue" in daily.columns


def test_monthly_sales(sample_data):
    prepared = prepare_sales_data(sample_data)

    monthly = get_monthly_sales(prepared)

    assert not monthly.empty
    assert "month" in monthly.columns


def test_category_sales(sample_data):
    prepared = prepare_sales_data(sample_data)

    result = get_category_sales(prepared)

    assert not result.empty
    assert "category" in result.columns


def test_city_sales(sample_data):
    prepared = prepare_sales_data(sample_data)

    result = get_city_sales(prepared)

    assert not result.empty
    assert "city" in result.columns


def test_top_products(sample_data):
    prepared = prepare_sales_data(sample_data)

    result = get_top_products(prepared, limit=3)

    assert len(result) <= 3


def test_invalid_product_limit(sample_data):
    prepared = prepare_sales_data(sample_data)

    with pytest.raises(ValueError):
        get_top_products(prepared, limit=0)


def test_processing_time(sample_data):
    prepared, kpis, elapsed = measure_processing_time(sample_data)

    assert len(prepared) == 200
    assert kpis["total_orders"] == 200
    assert elapsed >= 0


def test_inconsistent_total_amount(sample_data):
    sample_data.loc[0, "total_amount"] += 100

    with pytest.raises(ValueError):
        validate_sales_data(sample_data)


def test_inconsistent_final_amount(sample_data):
    sample_data.loc[0, "final_amount"] += 100

    with pytest.raises(ValueError):
        validate_sales_data(sample_data)
