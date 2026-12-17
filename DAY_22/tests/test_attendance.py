
"""Tests for Student Attendance Portal Level 22."""

import json

import numpy as np
import pandas as pd
import pytest

from src.data_generator import generate_dirty_data
from src.data_processor import (
    validate_input,
    calculate_statistics,
    clean_attendance,
    save_outputs
)


@pytest.fixture
def config():
    return {
        "total_records": 50000,
        "total_students": 1000,
        "attendance_min": 0,
        "attendance_max": 100,
        "missing_ratio": 0.05,
        "invalid_ratio": 0.02,
        "duplicate_ratio": 0.01,
        "random_seed": 42,
        "fill_strategy": "ffill_bfill",
        "group_columns": ["student_id", "subject"],
        "numeric_columns": ["attendance_percentage"],
        "input_file": "data/raw/test_attendance.csv",
        "output_file": "data/processed/test_clean.csv",
        "performance_file": "reports/test_performance.json"
    }


@pytest.fixture
def sample_data():
    return pd.DataFrame({
        "student_id": ["S1", "S1", "S1", "S2", "S2"],
        "date": pd.to_datetime([
            "2026-01-01",
            "2026-01-02",
            "2026-01-03",
            "2026-01-01",
            "2026-01-02"
        ]),
        "subject": [
            "Python", "Python", "Python",
            "Math", "Math"
        ],
        "attendance_percentage": [
            80, np.nan, 90, np.nan, 75
        ]
    })


def test_generate_50000_records(config):
    df = generate_dirty_data(config)

    assert len(df) == 50000


def test_generator_is_reproducible(config):
    first = generate_dirty_data(config)
    second = generate_dirty_data(config)

    pd.testing.assert_frame_equal(first, second)


def test_missing_values_are_generated(config):
    df = generate_dirty_data(config)

    assert df["attendance_percentage"].isna().sum() > 0


def test_invalid_values_are_generated(config):
    df = generate_dirty_data(config)

    values = pd.to_numeric(
        df["attendance_percentage"],
        errors="coerce"
    )

    assert ((values < 0) | (values > 100)).any()


def test_validate_input(sample_data):
    assert validate_input(sample_data) is True


def test_empty_dataset_fails():
    with pytest.raises(ValueError):
        validate_input(pd.DataFrame())


def test_missing_column_fails():
    df = pd.DataFrame({
        "student_id": ["S1"]
    })

    with pytest.raises(ValueError):
        validate_input(df)


def test_missing_student_id_fails():
    df = pd.DataFrame({
        "student_id": [None],
        "date": ["2026-01-01"],
        "subject": ["Python"],
        "attendance_percentage": [80]
    })

    with pytest.raises(ValueError):
        validate_input(df)


def test_standard_deviation():
    values = pd.Series([10, 20, 30])

    result = calculate_statistics(values)

    assert result["standard_deviation"] == 10.0


def test_statistics_ignore_invalid_percentages():
    values = pd.Series([50, 60, 120, -10, np.nan])

    result = calculate_statistics(values)

    assert result["count"] == 2
    assert result["missing_values"] == 3


def test_forward_backward_fill(sample_data, config):
    cleaned, report = clean_attendance(
        sample_data,
        config
    )

    assert cleaned["attendance_percentage"].isna().sum() == 0


def test_grouped_fill_does_not_cross_students(sample_data, config):
    cleaned, report = clean_attendance(
        sample_data,
        config
    )

    student_two = cleaned[
        cleaned["student_id"] == "S2"
    ]

    assert student_two["attendance_percentage"].iloc[0] == 75


def test_attendance_values_are_valid(sample_data, config):
    cleaned, report = clean_attendance(
        sample_data,
        config
    )

    assert cleaned["attendance_percentage"].between(
        0, 100
    ).all()


def test_duplicate_records_removed(config):
    df = pd.DataFrame({
        "student_id": ["S1", "S1", "S1"],
        "date": pd.to_datetime([
            "2026-01-01",
            "2026-01-01",
            "2026-01-02"
        ]),
        "subject": ["Python", "Python", "Python"],
        "attendance_percentage": [80, 80, 90]
    })

    cleaned, report = clean_attendance(df, config)

    assert len(cleaned) == 2


def test_missing_dates_removed(config):
    df = pd.DataFrame({
        "student_id": ["S1", "S1"],
        "date": ["2026-01-01", "invalid-date"],
        "subject": ["Python", "Python"],
        "attendance_percentage": [80, 90]
    })

    cleaned, report = clean_attendance(df, config)

    assert len(cleaned) == 1


def test_all_missing_values_use_fallback(config):
    df = pd.DataFrame({
        "student_id": ["S1", "S1"],
        "date": pd.to_datetime([
            "2026-01-01",
            "2026-01-02"
        ]),
        "subject": ["Python", "Python"],
        "attendance_percentage": [np.nan, np.nan]
    })

    cleaned, report = clean_attendance(df, config)

    assert cleaned["attendance_percentage"].notna().all()
    assert (cleaned["attendance_percentage"] == 0).all()


def test_unsupported_fill_strategy(sample_data, config):
    config["fill_strategy"] = "mean"

    with pytest.raises(ValueError):
        clean_attendance(sample_data, config)


def test_save_outputs(sample_data, config, tmp_path):
    config["output_file"] = str(
        tmp_path / "processed" / "clean.csv"
    )

    config["performance_file"] = str(
        tmp_path / "reports" / "performance.json"
    )

    cleaned, report = clean_attendance(
        sample_data,
        config
    )

    output, performance = save_outputs(
        cleaned,
        report,
        config
    )

    assert output.exists()
    assert performance.exists()

    with open(performance, encoding="utf-8") as file:
        saved_report = json.load(file)

    assert "processing_time_seconds" in saved_report


def test_report_has_performance_metrics(sample_data, config):
    cleaned, report = clean_attendance(
        sample_data,
        config
    )

    assert report["processing_time_seconds"] >= 0
    assert report["records_per_second"] >= 0
    assert report["records_processed"] == len(sample_data)


def test_cleaned_dataset_has_no_duplicate_keys(config):
    df = generate_dirty_data(config)

    cleaned, report = clean_attendance(df, config)

    assert not cleaned.duplicated(
        subset=["student_id", "subject", "date"]
    ).any()


def test_missing_values_after_cleaning(sample_data, config):
    cleaned, report = clean_attendance(
        sample_data,
        config
    )

    assert report["missing_values_after"] == 0
