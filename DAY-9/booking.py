
import pandas as pd
from pathlib import Path
from datetime import datetime

from config import (
    WORKING_HOURS,
    APPOINTMENT_DURATION,
    MAX_APPOINTMENTS_PER_DAY,
    APPOINTMENT_STATUSES
)

DATA_FILE = Path(__file__).parent / "appointments.csv"


# Load appointment records
def load_appointments():
    if not DATA_FILE.exists():
        raise FileNotFoundError("Appointment dataset not found!")

    df = pd.read_csv(DATA_FILE)

    required_columns = [
        "appointment_id",
        "patient_id",
        "doctor_id",
        "doctor_name",
        "specialization",
        "appointment_date",
        "appointment_time",
        "status",
        "age",
        "previous_visits"
    ]

    if not all(column in df.columns for column in required_columns):
        raise ValueError("Dataset is missing required columns!")

    if df["appointment_id"].duplicated().any():
        raise ValueError("Duplicate appointment IDs found!")

    if not df["status"].isin(APPOINTMENT_STATUSES).all():
        raise ValueError("Invalid appointment status!")

    df["appointment_date"] = pd.to_datetime(
        df["appointment_date"], errors="coerce"
    )

    if df["appointment_date"].isnull().any():
        raise ValueError("Invalid appointment dates found!")

    return df


# Check doctor availability
def check_availability(df, doctor_id, date, time):
    start = datetime.strptime(WORKING_HOURS["start"], "%H:%M").time()
    end = datetime.strptime(WORKING_HOURS["end"], "%H:%M").time()

    try:
        appointment_time = datetime.strptime(time, "%H:%M").time()
        appointment_date = pd.to_datetime(date).normalize()
    except ValueError:
        raise ValueError("Invalid date or time format!")

    if appointment_time < start or appointment_time >= end:
        raise ValueError("Appointment is outside working hours!")

    matching = df[
        (df["doctor_id"] == doctor_id) &
        (df["appointment_date"] == appointment_date) &
        (df["appointment_time"] == time) &
        (df["status"] != "Cancelled")
    ]

    if not matching.empty:
        return False

    daily_count = df[
        (df["doctor_id"] == doctor_id) &
        (df["appointment_date"] == appointment_date) &
        (df["status"] != "Cancelled")
    ]

    if len(daily_count) >= MAX_APPOINTMENTS_PER_DAY:
        return False

    return True


# Book an appointment
def book_appointment(
    df,
    appointment_id,
    patient_id,
    doctor_id,
    doctor_name,
    specialization,
    date,
    time,
    age,
    previous_visits
):
    if not all([
        appointment_id,
        patient_id,
        doctor_id,
        doctor_name,
        specialization
    ]):
        raise ValueError("Required information cannot be empty!")

    if appointment_id in df["appointment_id"].values:
        raise ValueError("Appointment ID already exists!")

    if not 0 <= age <= 120:
        raise ValueError("Invalid patient age!")

    if previous_visits < 0:
        raise ValueError("Previous visits cannot be negative!")

    if not check_availability(df, doctor_id, date, time):
        raise ValueError("Doctor is not available at this time!")

    new_appointment = pd.DataFrame([{
        "appointment_id": appointment_id,
        "patient_id": patient_id,
        "doctor_id": doctor_id,
        "doctor_name": doctor_name,
        "specialization": specialization,
        "appointment_date": pd.to_datetime(date),
        "appointment_time": time,
        "status": "Booked",
        "age": age,
        "previous_visits": previous_visits
    }])
    return pd.concat(
        [df, new_appointment],
        ignore_index=True
    )
# Cancel an appointment
def cancel_appointment(df, appointment_id):
    if appointment_id not in df["appointment_id"].values:
        raise ValueError("Appointment not found!")
    index = df.index[
        df["appointment_id"] == appointment_id
    ][0]
    if df.loc[index, "status"] != "Booked":
        raise ValueError("Only booked appointments can be cancelled!")
    df = df.copy()
    df.loc[index, "status"] = "Cancelled"
    return df
