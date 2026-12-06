
import duckdb
import pytest


@pytest.fixture
def hospital_db():
    connection = duckdb.connect(":memory:")

    connection.execute("""
        CREATE TABLE patients (
            patient_id INTEGER,
            patient_name VARCHAR
        )
    """)

    connection.execute("""
        CREATE TABLE doctors (
            doctor_id INTEGER,
            doctor_name VARCHAR
        )
    """)

    connection.execute("""
        CREATE TABLE appointments (
            appointment_id INTEGER,
            patient_id INTEGER,
            doctor_id INTEGER
        )
    """)

    connection.execute("""
        INSERT INTO patients VALUES
        (1, 'Asha'),
        (2, 'Ravi'),
        (3, 'Meera')
    """)

    connection.execute("""
        INSERT INTO doctors VALUES
        (1, 'Dr. Kumar'),
        (2, 'Dr. Priya')
    """)

    connection.execute("""
        INSERT INTO appointments VALUES
        (101, 1, 1),
        (102, 2, 2)
    """)

    yield connection
    connection.close()


def test_inner_join(hospital_db):
    result = hospital_db.execute("""
        SELECT COUNT(*)
        FROM appointments a
        INNER JOIN patients p
        ON a.patient_id = p.patient_id
    """).fetchone()[0]

    assert result == 2


def test_left_join(hospital_db):
    result = hospital_db.execute("""
        SELECT COUNT(*)
        FROM patients p
        LEFT JOIN appointments a
        ON p.patient_id = a.patient_id
    """).fetchone()[0]

    assert result == 3


def test_right_join(hospital_db):
    result = hospital_db.execute("""
        SELECT COUNT(*)
        FROM appointments a
        RIGHT JOIN doctors d
        ON a.doctor_id = d.doctor_id
    """).fetchone()[0]

    assert result == 2


def test_full_outer_join(hospital_db):
    result = hospital_db.execute("""
        SELECT COUNT(*)
        FROM patients p
        FULL OUTER JOIN appointments a
        ON p.patient_id = a.patient_id
    """).fetchone()[0]

    assert result == 3


def test_unmatched_patient(hospital_db):
    result = hospital_db.execute("""
        SELECT COUNT(*)
        FROM patients p
        LEFT JOIN appointments a
        ON p.patient_id = a.patient_id
        WHERE a.appointment_id IS NULL
    """).fetchone()[0]

    assert result == 1


def test_unmatched_doctor(hospital_db):
    hospital_db.execute("""
        INSERT INTO doctors VALUES (3, 'Dr. Unassigned')
    """)

    result = hospital_db.execute("""
        SELECT COUNT(*)
        FROM appointments a
        RIGHT JOIN doctors d
        ON a.doctor_id = d.doctor_id
        WHERE a.appointment_id IS NULL
    """).fetchone()[0]

    assert result == 1
