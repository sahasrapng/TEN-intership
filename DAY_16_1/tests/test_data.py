import pytest
import pandas as pd
from data_generator import generate_sales
from dashboard_utils import (
    validate_sales_data,
    filter_sales,
    monthly_sales,
    category_sales,
    top_products
)


def test_generate_20000_records():
    df = generate_sales(20000)
    assert len(df) == 20000


def test_generated_data_has_required_columns():
    df = generate_sales(100)

    expected = [
        "transaction_id",
        "transaction_date",
        "product",
        "category",
        "region",
        "quantity",
        "unit_price",
        "discount",
        "revenue"
    ]

    assert all(column in df.columns for column in expected)


def test_generated_data_has_no_missing_values():
    df = generate_sales(100)
    assert not df.isnull().any().any()


def test_invalid_record_count():
    with pytest.raises(ValueError):
        generate_sales(0)


def test_invalid_date_range():
    with pytest.raises(ValueError):
        generate_sales(
            100,
            start_date="2025-01-01",
            end_date="2023-01-01"
        )


def test_validate_sales_data():
    df = generate_sales(100)
    result = validate_sales_data(df)

    assert len(result) == 100


def test_empty_dataset():
    with pytest.raises(ValueError):
        validate_sales_data(pd.DataFrame())


def test_missing_column():
    df = generate_sales(100).drop(columns=["revenue"])

    with pytest.raises(ValueError):
        validate_sales_data(df)


def test_duplicate_transaction_ids():
    df = generate_sales(100)
    df.loc[1, "transaction_id"] = df.loc[0, "transaction_id"]

    with pytest.raises(ValueError):
        validate_sales_data(df)


def test_negative_quantity():
    df = generate_sales(100)
    df.loc[0, "quantity"] = -2

    with pytest.raises(ValueError):
        validate_sales_data(df)


def test_invalid_discount():
    df = generate_sales(100)
    df.loc[0, "discount"] = 1.5

    with pytest.raises(ValueError):
        validate_sales_data(df)


def test_invalid_date():
    df = generate_sales(100)
    df["transaction_date"] = df["transaction_date"].astype(object)
    df.loc[0, "transaction_date"] = "invalid-date"

    with pytest.raises(ValueError):
        validate_sales_data(df)


def test_monthly_summary():
    df = generate_sales(500)
    result = monthly_sales(df)

    assert "revenue" in result.columns
    assert "transactions" in result.columns
    assert len(result) > 0


def test_category_summary():
    df = generate_sales(500)
    result = category_sales(df)

    assert "category" in result.columns
    assert "revenue" in result.columns


def test_top_products():
    df = generate_sales(500)
    result = top_products(df, limit=5)

    assert len(result) <= 5


def test_filter_sales():
    df = generate_sales(500)

    categories = [df["category"].iloc[0]]

    result = filter_sales(
        df,
        categories=categories
    )

    assert result["category"].isin(categories).all()


def test_invalid_top_product_limit():
    df = generate_sales(100)

    with pytest.raises(ValueError):
        top_products(df, limit=0)
