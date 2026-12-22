
import numpy as np
import pandas as pd
import pytest

from src.data_generator import generate_finance_data
from src.validation import validate_finance_data
from src.statistical_analysis import (
    calculate_skewness,
    run_anova
)


def test_generator_creates_75000_records():

    df = generate_finance_data(75000, 7)

    assert len(df) == 75000
    assert df["transaction_id"].is_unique


def test_generator_is_reproducible():

    df1 = generate_finance_data(100, 3)
    df2 = generate_finance_data(100, 3)

    pd.testing.assert_frame_equal(df1, df2)


@pytest.mark.parametrize(
    "count",
    [0, -1, 1.5, True, 1000001]
)
def test_invalid_record_count(count):

    with pytest.raises(ValueError):
        generate_finance_data(count)


def test_validation_accepts_data():

    df = generate_finance_data(100)

    validate_finance_data(df)


def test_empty_dataset_rejected():

    with pytest.raises(ValueError):
        validate_finance_data(pd.DataFrame())


def test_duplicate_ids_rejected():

    df = generate_finance_data(10)

    df.loc[1, "transaction_id"] = (
        df.loc[0, "transaction_id"]
    )

    with pytest.raises(ValueError):
        validate_finance_data(df)


def test_negative_expenses_rejected():

    df = generate_finance_data(10)

    df.loc[0, "expenses"] = -10

    with pytest.raises(ValueError):
        validate_finance_data(df)


def test_skewness_calculation():

    df = generate_finance_data(500)

    result = calculate_skewness(df)

    assert set(result["variable"]) == {
        "income",
        "expenses",
        "savings"
    }

    assert np.isfinite(result["skewness"]).all()


def test_anova_results():

    df = generate_finance_data(1000)

    result = run_anova(df)

    assert result["test"] == "One-way ANOVA"
    assert result["f_statistic"] >= 0
    assert 0 <= result["p_value"] <= 1
    assert len(result["group_means"]) == 5


def test_invalid_anova_alpha():

    df = generate_finance_data(100)

    with pytest.raises(ValueError):
        run_anova(df, alpha=1.0)


def test_missing_column_rejected():

    df = generate_finance_data(10)

    df = df.drop(columns=["income"])

    with pytest.raises(ValueError):
        validate_finance_data(df)
