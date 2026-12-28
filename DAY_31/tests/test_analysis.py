
import pandas as pd
import pytest

from src.data_generator import generate_jobs
from src.validation import validate_jobs
from src.analysis import (
    calculate_skewness,
    run_anova,
    run_complete_analysis
)


@pytest.fixture
def sample_data():
    return generate_jobs(500, 42)


def test_generate_95000_records():
    df = generate_jobs(95000, 42)

    assert len(df) == 95000
    assert df["job_id"].is_unique


def test_reproducible_generation():
    df1 = generate_jobs(100, 42)
    df2 = generate_jobs(100, 42)

    pd.testing.assert_frame_equal(df1, df2)


def test_empty_dataset():
    with pytest.raises(ValueError):
        generate_jobs(0)


def test_negative_record_count():
    with pytest.raises(ValueError):
        generate_jobs(-10)


def test_invalid_record_count():
    with pytest.raises(ValueError):
        generate_jobs(10.5)


def test_dataset_validation(sample_data):
    assert validate_jobs(sample_data) is True


def test_missing_column(sample_data):
    sample_data = sample_data.drop(columns=["salary"])

    with pytest.raises(ValueError):
        validate_jobs(sample_data)


def test_duplicate_job_ids(sample_data):
    sample_data.loc[1, "job_id"] = sample_data.loc[0, "job_id"]

    with pytest.raises(ValueError):
        validate_jobs(sample_data)


def test_invalid_salary(sample_data):
    sample_data.loc[0, "salary"] = -100

    with pytest.raises(ValueError):
        validate_jobs(sample_data)


def test_skewness_analysis(sample_data):
    result = calculate_skewness(sample_data)

    assert len(result) == 4

    for category in result.values():
        assert "skewness" in category
        assert "interpretation" in category
        assert "outlier_count" in category


def test_anova_by_job_type(sample_data):
    result = run_anova(sample_data, "job_type")

    assert result["group_count"] == 4
    assert result["f_statistic"] >= 0
    assert 0 <= result["p_value"] <= 1


def test_anova_by_experience(sample_data):
    result = run_anova(
        sample_data,
        "experience_level"
    )

    assert result["group_count"] == 3
    assert "reject_null_hypothesis" in result


def test_anova_single_group():
    df = pd.DataFrame({
        "salary": [30000, 40000, 50000],
        "job_type": ["Full-time"] * 3
    })

    with pytest.raises(ValueError):
        run_anova(df, "job_type")


def test_complete_analysis(sample_data, tmp_path):
    config = {
        "report_directory": str(tmp_path),
        "significance_level": 0.05
    }

    report = run_complete_analysis(
        sample_data,
        config
    )

    assert report["record_count"] == 500
    assert "anova_by_job_type" in report
    assert "anova_by_experience" in report

    assert (tmp_path / "salary_scatter.png").exists()
    assert (tmp_path / "salary_boxplot.png").exists()
    assert (tmp_path / "statistical_report.json").exists()
