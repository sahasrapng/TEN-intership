
"""Tests for the Level 27 feature engineering pipeline."""

import pandas as pd
import pytest

from src.data_generator import generate_data
from src.validation import validate_data
from src.feature_engineering import engineer_features
from src.modeling import train_and_compare


@pytest.fixture
def sample_data():
    return generate_data(records=500, random_seed=42)


def test_generate_record_count(sample_data):
    assert len(sample_data) == 500


def test_generate_reproducible_data():
    first = generate_data(200, 42)
    second = generate_data(200, 42)

    pd.testing.assert_frame_equal(first, second)


def test_invalid_record_count():
    with pytest.raises(ValueError):
        generate_data(10)


def test_validation_success(sample_data):
    assert validate_data(sample_data) is True


def test_validation_rejects_empty_data():
    with pytest.raises(ValueError):
        validate_data(pd.DataFrame())


def test_validation_rejects_missing_columns(sample_data):
    broken = sample_data.drop(columns=["rent"])

    with pytest.raises(ValueError):
        validate_data(broken)


def test_validation_rejects_negative_income(sample_data):
    broken = sample_data.copy()
    broken.loc[0, "monthly_income"] = -100

    with pytest.raises(ValueError):
        validate_data(broken)


def test_validation_rejects_invalid_discipline(sample_data):
    broken = sample_data.copy()
    broken.loc[0, "financial_discipline"] = 1.5

    with pytest.raises(ValueError):
        validate_data(broken)


def test_feature_engineering_adds_helpers(sample_data):
    result, _, features = engineer_features(sample_data)

    assert "rent_to_income_ratio" in result.columns
    assert "month_sin" in result.columns
    assert "income_discipline_interaction" in result.columns
    assert len(features) > 8


def test_feature_engineering_has_no_missing_values(sample_data):
    result, _, features = engineer_features(sample_data)

    assert result[features].notna().all().all()


def test_target_not_used_as_feature(sample_data):
    result, base, engineered = engineer_features(sample_data)

    assert "monthly_savings" not in base
    assert "monthly_savings" not in engineered


def test_model_comparison(sample_data):
    result, base, engineered = engineer_features(sample_data)

    metrics, predictions, _ = train_and_compare(
        result,
        base,
        engineered
    )

    assert -1 <= metrics["baseline_r2"] <= 1
    assert -1 <= metrics["engineered_r2"] <= 1
    assert len(predictions) == 100
    assert "r2_improvement" in metrics


def test_model_rejects_invalid_test_size(sample_data):
    result, base, engineered = engineer_features(sample_data)

    with pytest.raises(ValueError):
        train_and_compare(
            result,
            base,
            engineered,
            test_size=1.0
        )


def test_model_rejects_small_dataset(sample_data):
    result, base, engineered = engineer_features(sample_data)

    with pytest.raises(ValueError):
        train_and_compare(
            result.iloc[:10],
            base,
            engineered
        )
