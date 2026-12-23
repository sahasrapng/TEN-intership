
import numpy as np
import pytest

from src.data_generator import generate_customers
from src.validation import validate_customers
from src.segmentation import segment_customers


def test_generator():
    assert len(generate_customers(500)) == 500


def test_invalid_record_count():
    with pytest.raises(ValueError):
        generate_customers(10)


def test_valid_data():
    validate_customers(generate_customers(300))


def test_missing_column():
    df = generate_customers(300).drop(columns=["debt"])

    with pytest.raises(ValueError):
        validate_customers(df)


def test_duplicate_ids():
    df = generate_customers(300)
    df.loc[1, "customer_id"] = df.loc[0, "customer_id"]

    with pytest.raises(ValueError):
        validate_customers(df)


def test_missing_values():
    df = generate_customers(300)
    df.loc[0, "monthly_income"] = np.nan

    with pytest.raises(ValueError):
        validate_customers(df)


def test_invalid_savings():
    df = generate_customers(300)
    df.loc[0, "savings_rate"] = 1.5

    with pytest.raises(ValueError):
        validate_customers(df)


def test_segmentation():
    df = generate_customers(600)

    result, scores, best_k = segment_customers(
        df,
        2,
        4,
        300
    )

    assert len(result) == 600
    assert result["cluster"].nunique() == best_k
    assert best_k in scores


def test_invalid_cluster_range():
    with pytest.raises(ValueError):
        segment_customers(
            generate_customers(300),
            1,
            4,
            200
        )


def test_non_numeric_data():
    df = generate_customers(300)
    df["age"] = "unknown"

    with pytest.raises(TypeError):
        validate_customers(df)
