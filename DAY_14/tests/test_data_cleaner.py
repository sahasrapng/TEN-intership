import pandas as pd
import pytest

from data_cleaner import (
    generate_dirty_dataset,
    validate_dataset,
    clean_dataset,
    calculate_standard_deviation
)


@pytest.fixture
def sample_data():
    return pd.DataFrame({
        "product_id": [1, 2, 3, 4],
        "product_name": ["Laptop", None, "Phone", "Tablet"],
        "price": [50000, None, 20000, 30000],
        "rating": [4.5, 4.0, None, 3.8],
        "stock": [10, 20, None, 40]
    })


def test_generate_10000_records():
    df = generate_dirty_dataset(10000)
    assert len(df) == 10050


def test_dataset_validation(sample_data):
    assert validate_dataset(sample_data) is None


def test_empty_dataset():
    with pytest.raises(ValueError):
        validate_dataset(pd.DataFrame())


def test_missing_columns():
    with pytest.raises(ValueError):
        validate_dataset(pd.DataFrame({"price": [100]}))


def test_forward_backward_fill(sample_data):
    cleaned, report = clean_dataset(sample_data)

    assert cleaned.isna().sum().sum() == 0
    assert report["missing_values_after_fill"] == 0


def test_standard_deviation(sample_data):
    result = calculate_standard_deviation(sample_data)

    assert "price" in result
    assert result["price"]["standard_deviation"] is not None


def test_record_limit():
    df = generate_dirty_dataset(100)
    cleaned, report = clean_dataset(df, max_records=50)

    assert len(cleaned) <= 50


def test_invalid_record_limit(sample_data):
    with pytest.raises(ValueError):
        clean_dataset(sample_data, max_records=0)


def test_all_missing_numeric_values():
    df = pd.DataFrame({
        "product_id": [1, 2],
        "product_name": ["A", "B"],
        "price": [None, None],
        "rating": [None, None],
        "stock": [None, None]
    })

    cleaned, report = clean_dataset(df)

    assert cleaned[["price", "rating", "stock"]].isna().sum().sum() == 0


def test_duplicate_removal():
    df = pd.DataFrame({
        "product_id": [1, 1],
        "product_name": ["Laptop", "Laptop"],
        "price": [50000, 50000],
        "rating": [4.5, 4.5],
        "stock": [10, 10]
    })

    cleaned, report = clean_dataset(df)

    assert len(cleaned) == 1
    assert report["duplicates_removed"] == 1


def test_negative_values_are_cleaned():
    df = pd.DataFrame({
        "product_id": [1, 2],
        "product_name": ["A", "B"],
        "price": [-100, 200],
        "rating": [4.0, 3.0],
        "stock": [-5, 10]
    })

    cleaned, report = clean_dataset(df)

    assert (cleaned["price"] >= 0).all()
    assert (cleaned["stock"] >= 0).all()
