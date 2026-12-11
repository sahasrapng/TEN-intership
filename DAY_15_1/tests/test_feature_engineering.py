import pandas as pd
import pytest
from data_generator import generate_products
from feature_engineering import engineer_features


def test_generate_15000_records():
    df = generate_products(15000)
    assert len(df) == 15000


def test_feature_columns_exist():
    df = engineer_features(generate_products(100))

    expected = [
        "discount_ratio",
        "stock_availability_ratio",
        "price_component",
        "price_band",
        "month",
        "day_of_week",
        "is_weekend",
        "month_sin",
        "month_cos",
        "discount_rating_interaction",
        "seasonal_component"
    ]

    for column in expected:
        assert column in df.columns


def test_discount_ratio():
    df = engineer_features(generate_products(100))

    expected = (
        (df["original_price"] - df["price"])
        / df["original_price"]
    )

    assert (df["discount_ratio"] - expected).abs().max() < 1e-9


def test_no_missing_values():
    df = engineer_features(generate_products(100))
    assert not df.isnull().any().any()


def test_empty_dataset():
    df = generate_products(0) if False else pd.DataFrame()

    with pytest.raises(ValueError):
        engineer_features(df)


def test_invalid_price():
    df = generate_products(10)
    df.loc[0, "price"] = -10

    with pytest.raises(ValueError):
        engineer_features(df)


def test_price_above_original():
    df = generate_products(10)
    df.loc[0, "price"] = df.loc[0, "original_price"] + 10

    with pytest.raises(ValueError):
        engineer_features(df)


def test_invalid_rating():
    df = generate_products(10)
    df.loc[0, "rating"] = 8

    with pytest.raises(ValueError):
        engineer_features(df)


def test_invalid_capacity():
    df = generate_products(10)
    df.loc[0, "warehouse_capacity"] = 0

    with pytest.raises(ValueError):
        engineer_features(df)


def test_missing_column():
    df = generate_products(10).drop(columns=["rating"])

    with pytest.raises(ValueError):
        engineer_features(df)


def test_invalid_date():
    df = generate_products(10)
    df["order_date"] = df["order_date"].astype(object)
    df.loc[0, "order_date"] = "not-a-date"

    with pytest.raises(ValueError):
        engineer_features(df)
