
import json
from pathlib import Path

import duckdb


BASE_DIR = Path(__file__).resolve().parent

with open(BASE_DIR / "config.json", "r") as file:
    config = json.load(file)


def validate_config(settings):
    required = [
        "patients_count",
        "doctors_count",
        "appointments_count",
        "random_seed"
    ]

    for key in required:
        if key not in settings:
            raise ValueError(f"Missing setting: {key}")

        if not isinstance(settings[key], int) or settings[key] <= 0:
            raise ValueError(f"{key} must be a positive integer")

    if settings["patients_count"] < 1:
        raise ValueError("At least one patient is required")

    if settings["doctors_count"] < 1:
        raise ValueError("At least one doctor is required")


def generate_data():
    validate_config(config)

    database_path = BASE_DIR / config["database_file"]

    connection = duckdb.connect(str(database_path))

    try:
        connection.execute("""
            CREATE OR REPLACE TABLE patients AS
            SELECT
                i AS patient_id,
                'Patient_' || i AS patient_name,
                18 + (i % 65) AS age,
                CASE
                    WHEN i % 2 = 0 THEN 'Female'
                    ELSE 'Male'
                END AS gender
            FROM range(1, ?) AS t(i)
        """, [config["patients_count"] + 1])

        connection.execute("""
            CREATE OR REPLACE TABLE doctors AS
            SELECT
                i AS doctor_id,
                'Doctor_' || i AS doctor_name,
                CASE
                    WHEN i % 4 = 0 THEN 'Cardiology'
                    WHEN i % 4 = 1 THEN 'Neurology'
                    WHEN i % 4 = 2 THEN 'Dermatology'
                    ELSE 'Orthopedics'
                END AS department
            FROM range(1, ?) AS t(i)
        """, [config["doctors_count"] + 1])

        connection.execute("""
            CREATE OR REPLACE TABLE appointments AS
            SELECT
                i AS appointment_id,
                1 + (i % ?) AS patient_id,
                1 + (i % ?) AS doctor_id,
                DATE '2026-01-01' + CAST(i % 365 AS INTEGER) AS appointment_date,
                CASE
                    WHEN i % 3 = 0 THEN 'Completed'
                    WHEN i % 3 = 1 THEN 'Pending'
                    ELSE 'Cancelled'
                END AS status
            FROM range(1, ?) AS t(i)
        """, [
            config["patients_count"],
            config["doctors_count"],
            config["appointments_count"] + 1
        ])

        print("Hospital database generated successfully!")

        for table in ["patients", "doctors", "appointments"]:
            count = connection.execute(
                f"SELECT COUNT(*) FROM {table}"
            ).fetchone()[0]

            print(f"{table}: {count:,} records")

    finally:
        connection.close()


if __name__ == "__main__":
    generate_data()
