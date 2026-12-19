
"""Tests for attendance generation and dashboard calculations."""

import pandas as pd
import pytest

from src.data_generator import (
    generate_attendance_data,
    validate_attendance_data,
    load_settings
)

from src.dashboard_utils import (
    prepare_attendance_data,
    calculate_kpis,
    daily_attendance,
    monthly_attendance,
    student_summary
)


@pytest.fixture
def sample_data():
    return pd.DataFrame({
        "student_id": [
            "STU001", "STU001", "STU001",
            "STU002", "STU002", "STU002"
        ],
        "date": pd.to_datetime([
            "2026-01-01", "2026-01-02", "2026-01-03",
            "2026-01-01", "2026-01-02", "2026-01-03"
        ]),
        "department": [
            "CSE", "CSE", "CSE",
            "Data Science", "Data Science", "Data Science"
        ],
        "year": [3, 3, 3, 2, 2, 2],
        "status": [
            "Present", "Absent", "Late",
            "Present", "Leave", "Present"
        ]
    })


def test_settings_load():
    settings = load_settings()
    assert settings["record_count"] == 60000


def test_generate_60000_records():
    settings = load_settings()
    data = generate_attendance_data(settings)

    assert len(data) == 60000
    assert data["student_id"].nunique() == 600


def test_generated_data_validates():
    settings = load_settings()
    data = generate_attendance_data(settings)

    assert validate_attendance_data(data) is True


def test_missing_column_raises_error(sample_data):
    broken = sample_data.drop(columns=["department"])

    with pytest.raises(ValueError, match="Missing required columns"):
        validate_attendance_data(broken)


def test_empty_dataset_raises_error(sample_data):
    with pytest.raises(ValueError, match="empty"):
        validate_attendance_data(sample_data.iloc[0:0])


def test_missing_values_raise_error(sample_data):
    broken = sample_data.copy()
    broken.loc[0, "student_id"] = None

    with pytest.raises(ValueError, match="missing values"):
        validate_attendance_data(broken)


def test_invalid_status_raises_error(sample_data):
    broken = sample_data.copy()
    broken.loc[0, "status"] = "Unknown"

    with pytest.raises(ValueError, match="unsupported"):
        validate_attendance_data(broken)


def test_prepare_data_adds_columns(sample_data):
    result = prepare_attendance_data(sample_data)

    assert "month" in result.columns
    assert "day_name" in result.columns
    assert "attended" in result.columns
    assert "absent" in result.columns


def test_present_and_late_count_as_attended(sample_data):
    result = prepare_attendance_data(sample_data)

    assert result["attended"].sum() == 4


def test_leave_is_excluded_from_attendance_denominator(sample_data):
    result = prepare_attendance_data(sample_data)
    kpis = calculate_kpis(result)

    assert kpis["attendance_rate"] == 80.0


def test_kpi_record_count(sample_data):
    result = prepare_attendance_data(sample_data)
    kpis = calculate_kpis(result)

    assert kpis["total_records"] == 6
    assert kpis["total_students"] == 2


def test_daily_attendance_returns_three_days(sample_data):
    result = prepare_attendance_data(sample_data)
    daily = daily_attendance(result)

    assert len(daily) == 3
    assert "attendance_rate" in daily.columns


def test_monthly_attendance_returns_one_month(sample_data):
    result = prepare_attendance_data(sample_data)
    monthly = monthly_attendance(result)

    assert len(monthly) == 1
    assert monthly.iloc[0]["month"] == "2026-01"


def test_student_summary_returns_two_students(sample_data):
    result = prepare_attendance_data(sample_data)
    summary = student_summary(result)

    assert len(summary) == 2
    assert "attendance_rate" in summary.columns


def test_all_leave_data_has_zero_attendance(sample_data):
    broken = sample_data.copy()
    broken["status"] = "Leave"

    result = prepare_attendance_data(broken)
    kpis = calculate_kpis(result)

    assert kpis["attendance_rate"] == 0.0
    assert kpis["absence_rate"] == 0.0


def test_invalid_input_type():
    with pytest.raises(TypeError):
        validate_attendance_data("not a dataframe")
