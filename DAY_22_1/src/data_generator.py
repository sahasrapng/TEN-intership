
"""Generate synthetic student attendance database records."""

import random
from datetime import date, timedelta


DEPARTMENTS = [
    "CSE",
    "ECE",
    "EEE",
    "MECH",
    "CIVIL"
]

STATUSES = [
    "Present",
    "Absent",
    "Late"
]


def generate_data(connection, config, record_count=None):
    """Generate students, courses, enrollments and attendance."""

    rng = random.Random(config["random_seed"])

    students_count = int(config["students_count"])
    courses_count = int(config["courses_count"])

    attendance_count = (
        record_count
        if record_count is not None
        else int(config["attendance_records"])
    )

    batch_size = int(config["batch_size"])

    if min(
        students_count,
        courses_count,
        attendance_count,
        batch_size
    ) <= 0:
        raise ValueError("All record counts must be positive.")

    cursor = connection.cursor()

    # Generate students.
    students = [
        (
            student_id,
            f"Student_{student_id}",
            rng.choice(DEPARTMENTS),
            rng.randint(1, 4)
        )
        for student_id in range(1, students_count + 1)
    ]

    cursor.executemany("""
        INSERT INTO students
        (student_id, student_name, department, year)
        VALUES (?, ?, ?, ?)
    """, students)

    # Generate courses.
    courses = [
        (
            course_id,
            f"Course_{course_id}",
            rng.randint(2, 5)
        )
        for course_id in range(1, courses_count + 1)
    ]

    cursor.executemany("""
        INSERT INTO courses
        (course_id, course_name, credits)
        VALUES (?, ?, ?)
    """, courses)

    # Generate enrollment records in batches.
    enrollment_rows = []

    for student_id in range(1, students_count + 1):
        course_id = ((student_id - 1) % courses_count) + 1

        enrollment_rows.append((
            student_id,
            course_id,
            "2026-01-01"
        ))

    cursor.executemany("""
        INSERT INTO enrollments
        (student_id, course_id, enrollment_date)
        VALUES (?, ?, ?)
    """, enrollment_rows)

    # Generate attendance records in batches.
    start_date = date(2026, 1, 1)
    batch = []

    for attendance_id in range(1, attendance_count + 1):

        # Some records deliberately have unmatched IDs.
        student_id = rng.randint(
            1,
            students_count + max(1, students_count // 100)
        )

        course_id = rng.randint(
            1,
            courses_count + max(1, courses_count // 10)
        )

        attendance_date = (
            start_date + timedelta(days=rng.randint(0, 179))
        )

        status = rng.choice(STATUSES)

        batch.append((
            attendance_id,
            student_id,
            course_id,
            attendance_date.isoformat(),
            status
        ))

        if len(batch) >= batch_size:
            cursor.executemany("""
                INSERT INTO attendance
                (attendance_id, student_id, course_id,
                 attendance_date, status)
                VALUES (?, ?, ?, ?, ?)
            """, batch)

            batch.clear()

    if batch:
        cursor.executemany("""
            INSERT INTO attendance
            (attendance_id, student_id, course_id,
             attendance_date, status)
            VALUES (?, ?, ?, ?, ?)
        """, batch)

    connection.commit()

    return {
        "students": students_count,
        "courses": courses_count,
        "enrollments": len(enrollment_rows),
        "attendance": attendance_count
    }
