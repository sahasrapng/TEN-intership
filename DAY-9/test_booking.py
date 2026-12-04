
import pandas as pd
import pytest

from booking import (
    load_appointments,
    check_availability,
    book_appointment,
    cancel_appointment
)


@pytest.fixture
def sample_data():
    return pd.DataFrame({
        "appointment_id": ["A001", "A002"],
        "patient_id": ["P001", "P002"],
        "doctor_id": ["D01", "D02"],
        "doctor_name": ["Dr. Meera", "Dr. Arjun"],
        "specialization": ["Cardiology", "Dermatology"],
        "appointment_date": pd.to_datetime([
            "2026-12-10", "2026-12-10"
        ]),
        "appointment_time": ["09:00", "10:00"],
        "status": ["Booked", "Booked"],
        "age": [45, 29],
        "previous_visits": [3, 1]
    })


def test_load_appointments():
    df = load_appointments()
    assert len(df) == 9
    assert "appointment_id" in df.columns


def test_available_doctor(sample_data):
    assert check_availability(
        sample_data, "D01", "2026-12-10", "11:00"
    ) is True


def test_unavailable_doctor(sample_data):
    assert check_availability(
        sample_data, "D01", "2026-12-10", "09:00"
    ) is False


def test_booking_success(sample_data):
    result = book_appointment(
        sample_data,
        "A003", "P003", "D01",
        "Dr. Meera", "Cardiology",
        "2026-12-10", "11:00", 35, 2
    )

    assert len(result) == 3
    assert result.iloc[-1]["status"] == "Booked"


def test_duplicate_appointment_id(sample_data):
    with pytest.raises(ValueError):
        book_appointment(
            sample_data,
            "A001", "P003", "D01",
            "Dr. Meera", "Cardiology",
            "2026-12-10", "11:00", 35, 2
        )


def test_invalid_age(sample_data):
    with pytest.raises(ValueError):
        book_appointment(
            sample_data,
            "A003", "P003", "D01",
            "Dr. Meera", "Cardiology",
            "2026-12-10", "11:00", 150, 2
        )
      
def test_cancel_appointment(sample_data):
    result = cancel_appointment(sample_data, "A001")
    assert result.loc[0, "status"] == "Cancelled"


def test_cancel_nonexistent_appointment(sample_data):
    with pytest.raises(ValueError):
        cancel_appointment(sample_data, "A999")


def test_invalid_appointment_time(sample_data):
    with pytest.raises(ValueError):
        check_availability(
            sample_data, "D01", "2026-12-10", "18:00"
        )
