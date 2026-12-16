
"""Tests for Student Attendance Portal."""

import pandas as pd
import pytest

from data_processor import (
    generate_attendance_data,
    validate_attendance_data,
    calculate_attendance,
    perform_statistical_analysis,
    cluster_students,
    process_attendance
)


@pytest.fixture
def sample_data():
    return pd.DataFrame({
        "student_id": [1001, 1001, 1002, 1002, 1003, 1003],
        "department": ["CSE", "CSE", "ECE", "ECE", "EEE", "EEE"],
        "date": pd.to_datetime([
            "2026-01-01",
            "2026-01-02",
            "2026-01-01",
            "2026-01-02",
            "2026-01-01",
            "2026-01-02"
        ]),
        "status": [
            "Present", "Absent",
            "Present", "Late",
            "Absent", "Absent"
        ]
    })


def test_generate_attendance_data():
    settings = {
        "total_students": 10,
        "total_days": 10,
        "target_records": 100,
        "random_seed": 42
    }

    data = generate_attendance_data(settings)

    assert len(data) == 100
    assert data["student_id"].nunique() == 10


def test_invalid_record_count():
    settings = {
        "total_students": 10,
        "total_days": 10,
        "target_records": 50,
        "random_seed": 42
    }

    with pytest.raises(ValueError):
        generate_attendance_data(settings)


def test_valid_dataset(sample_data):
    assert validate_attendance_data(sample_data)


def test_empty_dataset():
    with pytest.raises(ValueError):
        validate_attendance_data(pd.DataFrame())


def test_missing_columns():
    data = pd.DataFrame({
        "student_id": [1001],
        "status": ["Present"]
    })

    with pytest.raises(ValueError):
        validate_attendance_data(data)


def test_missing_values(sample_data):
    data = sample_data.copy()
    data.loc[0, "department"] = None

    with pytest.raises(ValueError):
        validate_attendance_data(data)


def test_invalid_status(sample_data):
    data = sample_data.copy()
    data.loc[0, "status"] = "Unknown"

    with pytest.raises(ValueError):
        validate_attendance_data(data)


def test_duplicate_records(sample_data):
    data = pd.concat(
        [sample_data, sample_data.iloc[[0]]],
        ignore_index=True
    )

    with pytest.raises(ValueError):
        validate_attendance_data(data)


def test_invalid_student_id(sample_data):
    data = sample_data.copy()
    data.loc[0, "student_id"] = -1

    with pytest.raises(ValueError):
        validate_attendance_data(data)


def test_attendance_percentage(sample_data):
    summary = calculate_attendance(sample_data)

    student = summary[
        summary["student_id"] == 1001
    ].iloc[0]

    assert student["attendance_percentage"] == 50.0


def test_late_counted_as_attended(sample_data):
    summary = calculate_attendance(sample_data)

    student = summary[
        summary["student_id"] == 1002
    ].iloc[0]

    assert student["late_days"] == 1
    assert student["attendance_percentage"] == 100.0


def test_leave_excluded_from_denominator():
    data = pd.DataFrame({
        "student_id": [1001, 1001, 1001],
        "department": ["CSE", "CSE", "CSE"],
        "date": pd.to_datetime([
            "2026-01-01",
            "2026-01-02",
            "2026-01-03"
        ]),
        "status": ["Present", "Absent", "Leave"]
    })

    summary = calculate_attendance(data)

    assert summary.iloc[0]["attendance_percentage"] == 50.0


def test_custom_attendance_threshold(sample_data):
    summary = calculate_attendance(
        sample_data,
        threshold=60
    )

    student = summary[
        summary["student_id"] == 1001
    ].iloc[0]

    assert student["attendance_status"] == "Low Attendance"


def test_invalid_threshold(sample_data):
    with pytest.raises(ValueError):
        calculate_attendance(sample_data, threshold=150)


def test_statistical_analysis(sample_data):
    summary = calculate_attendance(sample_data)

    result = perform_statistical_analysis(
        sample_data,
        summary,
        threshold=75
    )

    assert "interpretation" in result
    assert "p_value" in result


def test_clustering(sample_data):
    summary = calculate_attendance(sample_data)

    result = cluster_students(
        summary,
        number_of_clusters=3
    )

    assert "cluster" in result.columns
    assert result["cluster"].nunique() == 3


def test_clustering_single_student(sample_data):
    summary = calculate_attendance(sample_data).iloc[[0]]

    with pytest.raises(ValueError):
        cluster_students(summary)


def test_process_attendance(sample_data):
    settings = {
        "attendance_threshold": 75,
        "number_of_clusters": 3,
        "random_seed": 42
    }

    clustered, report = process_attendance(
        sample_data,
        settings
    )

    assert len(clustered) == 3
    assert report["total_records"] == 6
    assert "average_attendance" in report


def test_attendance_percentage_range(sample_data):
    summary = calculate_attendance(sample_data)

    assert summary["attendance_percentage"].between(
        0, 100
    ).all()


def test_invalid_date(sample_data):
    data = sample_data.copy()
    data.loc[0, "date"] = "not-a-date"

    with pytest.raises(ValueError):
        validate_attendance_data(data)


def test_non_dataframe_input():
    with pytest.raises(TypeError):
        validate_attendance_data([1001, 1002])
