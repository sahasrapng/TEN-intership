import pytest
from data_generator import generate_products
from catalogue_analysis import (
    validate_data,
    calculate_skewness,
    perform_anova,
    run_analysis
)
@pytest.fixture
def sample_data():
    return generate_products(500, 42)
def test_generate_15000_records():
    df = generate_products(15000)
    assert len(df) == 15000
def test_generate_invalid_count():
    with pytest.raises(ValueError):
        generate_products(-10)
def test_validate_data(sample_data):
    validate_data(sample_data)
def test_empty_dataset():
    import pandas as pd
    with pytest.raises(ValueError):
        validate_data(pd.DataFrame())
def test_missing_column(sample_data):
    df = sample_data.drop(columns=["price"])
    with pytest.raises(ValueError):
        validate_data(df)
def test_duplicate_ids(sample_data):
    df = sample_data.copy()
    df.loc[1, "product_id"] = df.loc[0, "product_id"]
    with pytest.raises(ValueError):
        validate_data(df)
def test_negative_price(sample_data):
    df = sample_data.copy()
    df.loc[0, "price"] = -10
    with pytest.raises(ValueError):
        validate_data(df)
def test_invalid_rating(sample_data):
    df = sample_data.copy()
    df.loc[0, "rating"] = 7
    with pytest.raises(ValueError):
        validate_data(df)
def test_skewness(sample_data):
    result = calculate_skewness(sample_data)
    assert "price" in result
    assert "interpretation" in result["price"]
def test_anova(sample_data):
    result = perform_anova(sample_data)
    assert "price" in result
    assert "rating" in result
    assert "sales" in result
def test_analysis_execution(sample_data, tmp_path):
    result = run_analysis(sample_data, tmp_path)
    assert result["record_count"] == 500
    assert (tmp_path / "product_boxplots.png").exists()
def test_invalid_dataframe():
    with pytest.raises(TypeError):
        validate_data(None)
def test_non_finite_values(sample_data):
    df = sample_data.copy()
    df.loc[0, "price"] = float("inf")
    with pytest.raises(ValueError):
        validate_data(df)
