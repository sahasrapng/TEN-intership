import pytest
import pandas as pd
from data_generator import generate_catalogue
from catalogue import analyze_catalogue
from config import validate_catalogue

@pytest.fixture
def sample_data():
    return generate_catalogue(
        record_count=100,
        output_path="data/test_products.csv"
    )

def test_valid_catalogue(sample_data):
    result = validate_catalogue(sample_data)
    assert len(result) == 100
  
def test_5000_records():
    data = generate_catalogue(
        record_count=5000,
        output_path="data/test_5000.csv"
    )
    assert len(data) == 5000

def test_catalogue_analysis(sample_data):
    processed, categories, summary = analyze_catalogue(sample_data)

    assert len(processed) == 100
    assert "cluster" in processed.columns
    assert len(categories) > 0
    assert summary["total_products"] == 100

def test_empty_catalogue():
    with pytest.raises(ValueError):
        validate_catalogue(pd.DataFrame())

def test_negative_price(sample_data):
    sample_data.loc[0, "price"] = -100

    with pytest.raises(ValueError):
        validate_catalogue(sample_data)

def test_invalid_rating(sample_data):
    sample_data.loc[0, "rating"] = 8

    with pytest.raises(ValueError):
        validate_catalogue(sample_data)

def test_duplicate_product_id(sample_data):
    sample_data.loc[1, "product_id"] = 1

    with pytest.raises(ValueError):
        validate_catalogue(sample_data)

def test_missing_values(sample_data):
    sample_data.loc[0, "price"] = None

    with pytest.raises(ValueError):
        validate_catalogue(sample_data)

def test_missing_column(sample_data):
    sample_data = sample_data.drop(columns=["category"])

    with pytest.raises(ValueError):
        validate_catalogue(sample_data)

def test_invalid_cluster_count(sample_data):
    with pytest.raises(ValueError):
        analyze_catalogue(sample_data, cluster_count=0)

def test_negative_stock(sample_data):
    sample_data.loc[0, "stock"] = -10

    with pytest.raises(ValueError):
        validate_catalogue(sample_data)
