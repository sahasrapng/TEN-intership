import pytest

from src.data_generator import generate_dirty_transactions


@pytest.fixture
def dirty_data():
    return generate_dirty_transactions(records=300, seed=42)
