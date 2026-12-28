import pandas as pd
import pytest

from src.data_generator import generate_jobs
from src.feature_engineering import engineer_features
from src.model import evaluate_model
from src.validation import validate_jobs


def sample_data(count=6000):
    return generate_jobs(count, random_seed=42)


def test_generate_95000_records():
    df = generate_jobs(95000, 42)
    assert len(df) == 95000
    assert df["job_id"].is_unique


def test_generator_is_reproducible():
    first = generate_jobs(100, 42)
    second = generate_jobs(100, 42)
    pd.testing.assert_frame_equal(first, second)


@pytest.mark.parametrize("count", [0, -1, 1.5, True])
def test_invalid_record_count(count):
    with pytest.raises(ValueError):
        generate_jobs(count)


def test_validation_passes():
    assert validate_jobs(sample_data(100))


def test_validation_rejects_duplicate_ids():
    df = sample_data(100)
    df.loc[1, "job_id"] = df.loc[0, "job_id"]

    with pytest.raises(ValueError, match="Duplicate"):
        validate_jobs(df)


def test_validation_rejects_negative_salary():
    df = sample_data(100)
    df.loc[0, "salary"] = -100

    with pytest.raises(ValueError, match="Salary"):
        validate_jobs(df)


def test_validation_rejects_missing_column():
    df = sample_data(100).drop(columns=["salary"])

    with pytest.raises(ValueError, match="Missing columns"):
        validate_jobs(df)


def test_feature_engineering_creates_helper_variables():
    result = engineer_features(sample_data(100))

    expected = [
        "experience_squared",
        "experience_remote_interaction",
        "application_rate",
        "log_applications",
        "log_company_size",
        "posting_month",
        "posting_weekday",
        "month_sin",
        "month_cos",
        "recency_score",
    ]

    for column in expected:
        assert column in result.columns


def test_feature_engineering_rejects_empty_data():
    df = sample_data(10).iloc[0:0]

    with pytest.raises(ValueError):
        engineer_features(df)


def test_feature_engineering_has_no_missing_values():
    result = engineer_features(sample_data(100))

    assert not result.isna().any().any()


def test_model_returns_both_r2_scores():
    df = engineer_features(sample_data(6000))
    results = evaluate_model(df)

    assert "baseline" in results
    assert "engineered" in results
    assert -1 <= results["baseline"]["r2"] <= 1
    assert -1 <= results["engineered"]["r2"] <= 1


def test_engineered_features_improve_r2():
    df = engineer_features(sample_data(6000))
    results = evaluate_model(df)

    assert results["improvement_in_r2"] > 0


def test_model_rejects_small_dataset():
    df = engineer_features(sample_data(5))

    with pytest.raises(ValueError):
        evaluate_model(df)


def test_model_rejects_invalid_test_size():
    df = engineer_features(sample_data(100))

    with pytest.raises(ValueError):
        evaluate_model(df, test_size=1.0)
