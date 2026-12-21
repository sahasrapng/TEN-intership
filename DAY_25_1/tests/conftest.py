
import pytest

from src.data_generator import generate_transactions


@pytest.fixture
def sample_transactions():
    return generate_transactions(records=300, seed=42)
