
"""Database creation and connection management."""

import sqlite3
from pathlib import Path


def get_connection(database_path):
    """Create a SQLite database connection."""

    path = Path(database_path)
    path.parent.mkdir(parents=True, exist_ok=True)

    connection = sqlite3.connect(
        str(path),
        timeout=120
    )

    connection.execute("PRAGMA foreign_keys = ON")
    connection.execute("PRAGMA journal_mode = WAL")
    connection.execute("PRAGMA busy_timeout = 120000")

    return connection


def validate_sqlite_version():
    """Ensure SQLite supports RIGHT and FULL OUTER JOIN."""

    if sqlite3.sqlite_version_info < (3, 39, 0):
        raise RuntimeError(
            "SQLite 3.39.0 or newer is required."
        )


def create_tables(connection):
    """Create student attendance relational tables."""

    validate_sqlite_version()

    cursor = connection.cursor()

    cursor.executescript("""
        DROP TABLE IF EXISTS attendance;
        DROP TABLE IF EXISTS enrollments;
        DROP TABLE IF EXISTS courses;
        DROP TABLE IF EXISTS students;

        CREATE TABLE students (
            student_id INTEGER PRIMARY KEY,
            student_name TEXT NOT NULL,
            department TEXT NOT NULL,
            year INTEGER NOT NULL
        );

        CREATE TABLE courses (
            course_id INTEGER PRIMARY KEY,
            course_name TEXT NOT NULL,
            credits INTEGER NOT NULL
        );

        CREATE TABLE enrollments (
            enrollment_id INTEGER PRIMARY KEY,
            student_id INTEGER NOT NULL,
            course_id INTEGER NOT NULL,
            enrollment_date TEXT NOT NULL
        );

        CREATE TABLE attendance (
            attendance_id INTEGER PRIMARY KEY,
            student_id INTEGER NOT NULL,
            course_id INTEGER NOT NULL,
            attendance_date TEXT NOT NULL,
            status TEXT NOT NULL
        );

        CREATE INDEX idx_attendance_student
        ON attendance(student_id);

        CREATE INDEX idx_attendance_course
        ON attendance(course_id);

        CREATE INDEX idx_enrollment_student
        ON enrollments(student_id);

        CREATE INDEX idx_enrollment_course
        ON enrollments(course_id);

        CREATE INDEX idx_attendance_date
        ON attendance(attendance_date);
    """)

    connection.commit()
