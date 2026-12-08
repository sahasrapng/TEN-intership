
import pandas as pd
import pytest
from config import validate_data
@pytest.fixture
def valid_data():
    return pd.DataFrame({
        "date": ["2025-01-01", "2025-01-02"],
        "department": ["Cardiology", "Neurology"],
        "appointments": [20, 30],
        "revenue": [10000, 15000]
    })

def test_valid_dataset(valid_data):
    result = validate_data(valid_data)
    assert len(result) == 2


def test_empty_dataset():
    with pytest.raises(ValueError):
        validate_data(pd.DataFrame())


def test_missing_column():
    df = pd.DataFrame({
        "date": ["2025-01-01"],
        "revenue": [1000]
    })

    with pytest.raises(ValueError):
        validate_data(df)


def test_negative_revenue():
    df = pd.DataFrame({
        "date": ["2025-01-01"],
        "department": ["Cardiology"],
        "appointments": [10],
        "revenue": [-100]
    })

    with pytest.raises(ValueError):
        validate_data(df)


def test_negative_appointments():
    df = pd.DataFrame({
        "date": ["2025-01-01"],
        "department": ["Cardiology"],
        "appointments": [-5],
        "revenue": [1000]
    })

    with pytest.raises(ValueError):
        validate_data(df)


def test_invalid_date():
    df = pd.DataFrame({
        "date": ["invalid"],
        "department": ["Cardiology"],
        "appointments": [10],
        "revenue": [1000]
    })

    with pytest.raises(ValueError):
        validate_data(df)


def test_missing_values():
    df = pd.DataFrame({
        "date": ["2025-01-01"],
        "department": ["Cardiology"],
        "appointments": [None],
        "revenue": [1000]
    })

    with pytest.raises(ValueError):
        validate_data(df)


def test_blank_department():
    df = pd.DataFrame({
        "date": ["2025-01-01"],
        "department": [" "],
        "appointments": [10],
        "revenue": [1000]
    })

    with pytest.raises(ValueError):
        validate_data(df)
