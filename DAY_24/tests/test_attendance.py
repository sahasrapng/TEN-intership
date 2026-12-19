import numpy as np
import pandas as pd
import pytest

from src.data_generator import generate_attendance_data

from src.data_processor import (
    validate_attendance_data,
    build_student_features
)

from src.clustering import select_and_fit_clusters


def test_generator_creates_exact_60000_rows():

    data = generate_attendance_data(
        600, 100, 42
    )

    assert len(data) == 60000

    assert data["student_id"].nunique() == 600


def test_generator_is_reproducible():

    a = generate_attendance_data(8, 10, 7)

    b = generate_attendance_data(8, 10, 7)

    pd.testing.assert_frame_equal(a, b)


def test_missing_column_is_rejected():

    data = generate_attendance_data(3, 4)

    with pytest.raises(
        ValueError,
        match="Missing required"
    ):

        validate_attendance_data(
            data.drop(columns=["status"])
        )


def test_invalid_status_is_rejected():

    data = generate_attendance_data(3, 4)

    data.loc[0, "status"] = "Unknown"

    with pytest.raises(
        ValueError,
        match="Unsupported"
    ):

        validate_attendance_data(data)


def test_duplicate_student_date_is_rejected():

    data = generate_attendance_data(3, 4)

    data.loc[1, ["student_id", "date"]] = (
        data.loc[0, ["student_id", "date"]]
    )

    with pytest.raises(
        ValueError,
        match="Duplicate"
    ):

        validate_attendance_data(data)


def test_invalid_date_is_rejected():

    data = generate_attendance_data(3, 4)

    data.loc[0, "date"] = "not-a-date"

    with pytest.raises(
        ValueError,
        match="invalid"
    ):

        validate_attendance_data(data)


def test_expected_record_count_is_checked():

    data = generate_attendance_data(3, 4)

    with pytest.raises(
        ValueError,
        match="Expected"
    ):

        validate_attendance_data(
            data,
            expected_records=13
        )


def test_feature_engineering_returns_one_row_per_student():

    data = generate_attendance_data(12, 15)

    features = build_student_features(data)

    assert len(features) == 12

    assert features["student_id"].nunique() == 12

    assert features["attendance_rate"].between(
        0, 1
    ).all()


def test_leave_is_excluded_from_attendance_denominator():

    data = pd.DataFrame({

        "student_id": ["S1"] * 4,

        "department": ["D1"] * 4,

        "date": pd.date_range(
            "2026-01-01",
            periods=4
        ).strftime("%Y-%m-%d"),

        "status": [
            "Present",
            "Absent",
            "Leave",
            "Late"
        ]
    })

    features = build_student_features(data)

    student = features.iloc[0]

    assert student["attendance_rate"] == pytest.approx(
        2 / 3
    )

    assert student["leave_rate"] == pytest.approx(
        1 / 4
    )


def test_clustering_selects_valid_k():

    data = generate_attendance_data(40, 20)

    features = build_student_features(data)

    result = select_and_fit_clusters(
        features,
        2,
        5,
        42,
        5,
        100,
        40
    )

    assert 2 <= result["best_k"] <= 5

    assert (
        result["result"]["cluster"].nunique()
        == result["best_k"]
    )

    assert np.isfinite(
        result["scores"][0]["silhouette_score"]
    )


def test_clustering_rejects_too_few_students():

    data = generate_attendance_data(2, 5)

    features = build_student_features(data)

    with pytest.raises(
        ValueError,
        match="At least 3"
    ):

        select_and_fit_clusters(features)


def test_cluster_range_is_validated():

    features = build_student_features(
        generate_attendance_data(10, 10)
    )

    with pytest.raises(
        ValueError,
        match="Cluster range"
    ):

        select_and_fit_clusters(
            features,
            1,
            4
        )


def test_non_finite_features_are_rejected():

    features = build_student_features(
        generate_attendance_data(10, 10)
    )

    features.loc[0, "attendance_rate"] = np.nan

    with pytest.raises(
        ValueError,
        match="finite"
    ):

        select_and_fit_clusters(features)
