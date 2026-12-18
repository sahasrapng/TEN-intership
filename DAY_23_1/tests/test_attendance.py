
"""Automated tests for Student Attendance Portal Level 23.1."""

import numpy as np
import pandas as pd
import pytest

from pathlib import Path

from src.data_generator import generate_attendance
from src.feature_engineering import (
    validate_data,
    engineer_features,
    maximum_absence_streak
)
from src.model_trainer import train_model


@pytest.fixture
def config(tmp_path):

    reports = tmp_path / "reports"
    reports.mkdir()

    return {
        "total_students": 30,
        "attendance_days": 20,
        "expected_records": 600,
        "random_seed": 42,
        "historical_days": 16,
        "prediction_days": 4,
        "departments": ["CSE", "ECE", "EEE", "MECH", "CIVIL"],
        "start_date": "2026-01-01",
        "input_file": str(tmp_path / "raw" / "attendance.csv"),
        "processed_file": str(tmp_path / "processed" / "attendance.csv"),
        "feature_file": str(tmp_path / "features" / "features.csv"),
        "performance_file": str(reports / "performance.json"),
        "importance_file": str(reports / "importance.csv"),
        "model_file": str(reports / "model.joblib"),
        "comparison_file": str(reports / "comparison.json"),
        "test_size": 0.2,
        "n_estimators": 20,
        "max_depth": 5
    }


@pytest.fixture
def sample_data():

    records = []

    for student in range(1, 31):

        for day in range(20):

            status = (
                "Absent" if (day + student) % 7 == 0
                else "Late" if (day + student) % 11 == 0
                else "Leave" if (day + student) % 17 == 0
                else "Present"
            )

            records.append({
                "student_id": student,
                "department": (
                    ["CSE", "ECE", "EEE", "MECH", "CIVIL"]
                    [student % 5]
                ),
                "date": (
                    pd.Timestamp("2026-01-01")
                    + pd.Timedelta(days=day)
                ),
                "status": status
            })

    return pd.DataFrame(records)

def test_generate_exact_record_count(config):

    data = generate_attendance(config)

    assert len(data) == 600
    assert data["student_id"].nunique() == 30
    assert data["date"].nunique() == 20


def test_generator_reproducibility(config):

    first = generate_attendance(config)
    second = generate_attendance(config)

    pd.testing.assert_frame_equal(first, second)


def test_generated_file_exists(config):

    generate_attendance(config)

    assert Path(config["input_file"]).exists()


def test_invalid_student_count(config):

    config["total_students"] = 0

    with pytest.raises(ValueError):
        generate_attendance(config)


def test_empty_departments_rejected(config):

    config["departments"] = []

    with pytest.raises(ValueError):
        generate_attendance(config)

def test_validate_data(sample_data):

    result = validate_data(sample_data)

    assert len(result) == 600
    assert result["student_id"].nunique() == 30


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

    duplicated = pd.concat(
        [sample_data, sample_data.iloc[[0]]],
        ignore_index=True
    )

    with pytest.raises(ValueError):
        validate_data(duplicated)


def test_negative_student_id_rejected(sample_data):

    sample_data.loc[0, "student_id"] = -1

    with pytest.raises(ValueError):
        validate_data(sample_data)


def test_non_integer_student_id_rejected(sample_data):

    sample_data["student_id"] = sample_data[
        "student_id"
    ].astype(float)

    sample_data.loc[0, "student_id"] = 1.5

    with pytest.raises(ValueError):
        validate_data(sample_data)


def test_multiple_departments_for_student_rejected(sample_data):

    sample_data.loc[1, "department"] = "ECE"

    with pytest.raises(ValueError):
        validate_data(sample_data)


def test_empty_dataframe_rejected():

    with pytest.raises(ValueError):
        validate_data(pd.DataFrame())


def test_absence_streak():

    statuses = [
        "Present",
        "Absent",
        "Absent",
        "Leave",
        "Absent",
        "Absent",
        "Absent"
    ]

    assert maximum_absence_streak(statuses) == 3


def test_no_absence_streak():

    statuses = [
        "Present",
        "Late",
        "Present",
        "Leave"
    ]

    assert maximum_absence_streak(statuses) == 0


def test_feature_engineering(sample_data, config):

    result = engineer_features(sample_data, config)

    assert len(result) == 30

    expected_columns = [
        "present_ratio",
        "absent_ratio",
        "late_ratio",
        "leave_ratio",
        "attendance_rate",
        "weekday_attendance_rate",
        "weekend_attendance_rate",
        "first_half_attendance",
        "recent_half_attendance",
        "attendance_trend",
        "attendance_consistency",
        "attendance_std",
        "best_block_attendance",
        "worst_block_attendance",
        "monthly_attendance_mean",
        "monthly_attendance_std",
        "max_absence_streak",
        "future_attendance_percentage"
    ]

    for column in expected_columns:
        assert column in result.columns


def test_attendance_ratios_are_valid(sample_data, config):

    result = engineer_features(sample_data, config)

    ratio_columns = [
        "present_ratio",
        "absent_ratio",
        "late_ratio",
        "leave_ratio",
        "attendance_rate"
    ]

    for column in ratio_columns:

        assert result[column].between(0, 1).all()


def test_attendance_components_sum_to_one(sample_data, config):

    result = engineer_features(sample_data, config)

    total = (
        result["present_ratio"]
        + result["absent_ratio"]
        + result["late_ratio"]
    )

    np.testing.assert_allclose(
        total,
        1.0,
        atol=1e-9
    )


def test_future_target_range(sample_data, config):

    result = engineer_features(sample_data, config)

    assert result[
        "future_attendance_percentage"
    ].between(0, 100).all()


def test_feature_file_created(sample_data, config):

    engineer_features(sample_data, config)

    assert Path(config["feature_file"]).exists()


def test_wrong_attendance_days(sample_data, config):

    config["historical_days"] = 18

    with pytest.raises(ValueError):
        engineer_features(sample_data, config)


def test_unequal_student_records_rejected(sample_data, config):

    sample_data = sample_data.drop(
        sample_data.index[0]
    )

    with pytest.raises(ValueError):
        engineer_features(sample_data, config)


def test_model_training(sample_data, config):

    features = engineer_features(sample_data, config)

    result = train_model(features, config)

    assert "baseline_model" in result
    assert "engineered_model" in result
    assert "r2_improvement" in result


def test_model_metrics_valid(sample_data, config):

    features = engineer_features(sample_data, config)

    result = train_model(features, config)

    for model in [
        result["baseline_model"],
        result["engineered_model"]
    ]:

        # R2 may be negative, but must not exceed 1.
        assert np.isfinite(model["r2_score"])
        assert model["r2_score"] <= 1

        assert np.isfinite(model["mae"])
        assert model["mae"] >= 0

        assert np.isfinite(model["rmse"])
        assert model["rmse"] >= 0


def test_model_artifacts_created(sample_data, config):

    features = engineer_features(sample_data, config)

    train_model(features, config)

    assert Path(config["model_file"]).exists()
    assert Path(config["importance_file"]).exists()
    assert Path(config["comparison_file"]).exists()


def test_insufficient_model_data(config):

    with pytest.raises(ValueError):
        train_model(pd.DataFrame(), config)


def test_invalid_prediction_target(sample_data, config):

    features = engineer_features(sample_data, config)

    features["future_attendance_percentage"] = 150

    with pytest.raises(ValueError):
        train_model(features, config)


def test_missing_prediction_target(sample_data, config):

    features = engineer_features(sample_data, config)

    features["future_attendance_percentage"] = np.nan

    with pytest.raises(ValueError):
        train_model(features, config)


def test_duplicate_student_features(sample_data, config):

    features = engineer_features(sample_data, config)

    features = pd.concat(
        [features, features.iloc[[0]]],
        ignore_index=True
    )

    with pytest.raises(ValueError):
        train_model(features, config)


def test_missing_model_features(sample_data, config):

    features = engineer_features(sample_data, config)

    features.loc[0, "attendance_rate"] = np.nan

    with pytest.raises(ValueError):
        train_model(features, config)


def test_full_dataset_55000_records():

    config = {
        "total_students": 550,
        "attendance_days": 100,
        "expected_records": 55000,
        "random_seed": 42,
        "departments": ["CSE", "ECE", "EEE", "MECH", "CIVIL"],
        "start_date": "2026-01-01",
        "input_file": "data/raw/attendance.csv"
    }

    data = generate_attendance(config)

    assert len(data) == 55000
    assert data["student_id"].nunique() == 550
    assert data["date"].nunique() == 100
