
"""Shared test fixtures."""

import pytest

from src.data_generator import generate_transactions


@pytest.fixture
def sample_data():

    return generate_transactions(
        n_records=300,
        seed=7
    )
