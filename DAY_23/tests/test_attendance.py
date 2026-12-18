
"""Level 23 automated tests."""

import numpy as np
import pandas as pd
import pytest

from src.data_generator import generate_attendance
from src.data_processor import (
    validate_data,
    process_attendance,
    generate_student_summary
)
from src.statistical_analysis import (
    analyze_skewness,
    run_anova,
    perform_analysis
)


@pytest.fixture
def config(tmp_path):

    return {
        "total_students": 550,
        "attendance_days": 100,
        "random_seed": 42,
        "expected_records": 55000,
        "departments": ["CSE", "ECE", "EEE", "MECH", "CIVIL"],
        "statuses": ["Present", "Absent", "Late", "Leave"],
        "status_probabilities": [0.76, 0.14, 0.06, 0.04],
        "input_file": str(tmp_path / "raw" / "attendance.csv"),
        "processed_file": str(tmp_path / "processed" / "attendance.csv"),
        "summary_file": str(tmp_path / "summary.csv"),
        "analysis_file": str(tmp_path / "analysis.json"),
        "performance_file": str(tmp_path / "performance.json"),
        "plot_directory": str(tmp_path / "plots"),
        "significance_level": 0.05,
        "low_attendance_threshold": 75
    }


@pytest.fixture
def sample_data():

    return pd.DataFrame({
        "student_id": [1, 1, 2, 2, 3, 3],
        "department": ["CSE", "CSE", "ECE", "ECE", "EEE", "EEE"],
        "date": [
            "2026-01-01",
            "2026-01-02",
            "2026-01-01",
            "2026-01-02",
            "2026-01-01",
            "2026-01-02"
        ],
        "status": [
            "Present",
            "Absent",
            "Present",
            "Late",
            "Absent",
            "Present"
        ]
    })


def test_generate_exactly_55000_records(config):

    data = generate_attendance(config)

    assert len(data) == 55000
    assert data["student_id"].nunique() == 550
    assert data["date"].nunique() == 100


def test_generator_is_reproducible(config):

    first = generate_attendance(config)
    second = generate_attendance(config)

    pd.testing.assert_frame_equal(first, second)


def test_generated_file_exists(config):

    generate_attendance(config)

    from pathlib import Path

    assert Path(config["input_file"]).exists()


def test_validate_valid_data(sample_data):

    result = validate_data(sample_data)

    assert len(result) == 6


def test_missing_column_rejected(sample_data):

    sample_data = sample_data.drop(columns=["status"])

    with pytest.raises(ValueError):
        validate_data(sample_data)


def test_missing_values_rejected(sample_data):

    sample_data.loc[0, "status"] = None

    with pytest.raises(ValueError):
        validate_data(sample_data)


def test_invalid_status_rejected(sample_data):

    sample_data.loc[0, "status"] = "Unknown"

    with pytest.raises(ValueError):
        validate_data(sample_data)


def test_duplicate_records_rejected(sample_data):

    sample_data = pd.concat(
        [sample_data, sample_data.iloc[[0]]],
        ignore_index=True
    )

    with pytest.raises(ValueError):
        validate_data(sample_data)


def test_invalid_student_id_rejected(sample_data):

    sample_data["student_id"] = sample_data[
        "student_id"
    ].astype(float)

    sample_data.loc[0, "student_id"] = -1

    with pytest.raises(ValueError):
        validate_data(sample_data)


def test_empty_data_rejected():

    with pytest.raises(ValueError):
        validate_data(pd.DataFrame())


def test_leave_excluded_from_denominator(sample_data, config):

    processed = process_attendance(sample_data, config)

    assert "counted_day" in processed.columns

    assert processed["counted_day"].sum() == 6


def test_attendance_summary(sample_data, config):

    processed = process_attendance(sample_data, config)

    summary = generate_student_summary(processed, config)

    assert len(summary) == 3

    assert "attendance_percentage" in summary.columns

    assert summary["attendance_percentage"].between(
        0, 100
    ).all()


def test_skewness_analysis():

    summary = pd.DataFrame({
        "student_id": range(1, 7),
        "department": ["CSE"] * 6,
        "attendance_percentage": [50, 55, 60, 65, 70, 95]
    })

    result = analyze_skewness(summary)

    assert "CSE" in result
    assert result["CSE"]["skewness"] > 0
    assert result["CSE"]["outlier_count"] >= 0


def test_anova_returns_statistics():

    summary = pd.DataFrame({
        "department": (
            ["CSE"] * 4 + ["ECE"] * 4 + ["EEE"] * 4
        ),
        "attendance_percentage": [
            90, 91, 89, 92,
            70, 72, 71, 73,
            50, 52, 51, 53
        ]
    })

    result = run_anova(summary)

    assert result["f_statistic"] >= 0
    assert 0 <= result["p_value"] <= 1
    assert result["test"] == "One-way ANOVA"


def test_anova_rejects_insufficient_groups():

    summary = pd.DataFrame({
        "department": ["CSE", "CSE"],
        "attendance_percentage": [80, 85]
    })

    with pytest.raises(ValueError):
        run_anova(summary)


def test_analysis_creates_plots_and_report(config):

    dataframe = generate_attendance(config)

    processed = process_attendance(dataframe, config)

    summary = generate_student_summary(processed, config)

    perform_analysis(processed, summary, config)

    from pathlib import Path

    assert (
        Path(config["plot_directory"]) / "scatter_trends.png"
    ).exists()

    assert (
        Path(config["plot_directory"]) / "attendance_boxplot.png"
    ).exists()

    assert Path(config["analysis_file"]).exists()


def test_invalid_probability_configuration(config):

    config["status_probabilities"] = [0.5, 0.2, 0.1, 0.1]

    with pytest.raises(ValueError):
        generate_attendance(config)


def test_zero_student_count_rejected(config):

    config["total_students"] = 0

    with pytest.raises(ValueError):
        generate_attendance(config)
