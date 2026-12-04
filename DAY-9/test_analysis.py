
import pandas as pd
import pytest

from analysis import (
    appointment_summary,
    doctor_analysis,
    specialization_analysis,
    no_show_rate,
    age_statistics,
    appointment_status_test
)


@pytest.fixture
def sample_data():
    return pd.DataFrame({
        "doctor_name": [
            "Dr. Meera", "Dr. Arjun",
            "Dr. Meera", "Dr. Ravi",
            "Dr. Arjun", "Dr. Ravi"
        ],
        "specialization": [
            "Cardiology", "Dermatology",
            "Cardiology", "Neurology",
            "Dermatology", "Neurology"
        ],
        "status": [
            "Completed", "No-show",
            "No-show", "Completed",
            "Booked", "Cancelled"
        ],
        "age": [45, 29, 52, 34, 26, 61]
    })


def test_appointment_summary(sample_data):
    result = appointment_summary(sample_data)

    assert result["total"] == 6
    assert result["completed"] == 2
    assert result["no_show"] == 2


def test_doctor_analysis(sample_data):
    result = doctor_analysis(sample_data)

    assert len(result) == 3
    assert result["appointments"].sum() == 6


def test_specialization_analysis(sample_data):
    result = specialization_analysis(sample_data)

    assert len(result) == 3
    assert result["appointments"].sum() == 6


def test_no_show_rate(sample_data):
    assert no_show_rate(sample_data) == 33.33


def test_age_statistics(sample_data):
    result = age_statistics(sample_data)

    assert result["average_age"] == 41.17
    assert result["median_age"] == 39.5


def test_empty_summary():
    empty_df = pd.DataFrame(
        columns=["status", "doctor_name", "specialization", "age"]
    )

    assert appointment_summary(empty_df)["total"] == 0
    assert no_show_rate(empty_df) == 0.0
    assert len(doctor_analysis(empty_df)) == 0


def test_statistical_test(sample_data):
    result = appointment_status_test(sample_data)

    assert "chi_square" in result
    assert "p_value" in result
    assert result["p_value"] >= 0


def test_statistical_test_empty_data():
    empty_df = pd.DataFrame(
        columns=["specialization", "status"]
    )

    with pytest.raises(ValueError):
        appointment_status_test(empty_df)
