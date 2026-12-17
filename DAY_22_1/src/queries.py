
"""SQL INNER JOIN and OUTER JOIN queries."""

import time


JOIN_QUERIES = {
    "inner_join": """
        SELECT
            s.student_id,
            s.student_name,
            s.department,
            c.course_name,
            a.attendance_date,
            a.status
        FROM students AS s
        INNER JOIN attendance AS a
            ON s.student_id = a.student_id
        INNER JOIN courses AS c
            ON a.course_id = c.course_id
        ORDER BY s.student_id
    """,

    "left_outer_join": """
        SELECT
            s.student_id,
            s.student_name,
            a.attendance_id,
            a.status
        FROM students AS s
        LEFT OUTER JOIN attendance AS a
            ON s.student_id = a.student_id
        ORDER BY s.student_id
    """,

    "right_outer_join": """
        SELECT
            s.student_id,
            s.student_name,
            a.attendance_id,
            a.status
        FROM students AS s
        RIGHT OUTER JOIN attendance AS a
            ON s.student_id = a.student_id
        ORDER BY a.attendance_id
    """,

    "full_outer_join": """
        SELECT
            s.student_id,
            s.student_name,
            a.attendance_id,
            a.status
        FROM students AS s
        FULL OUTER JOIN attendance AS a
            ON s.student_id = a.student_id
        ORDER BY a.attendance_id
    """,

    "enrollment_join": """
        SELECT
            s.student_id,
            s.student_name,
            c.course_name,
            e.enrollment_date
        FROM students AS s
        INNER JOIN enrollments AS e
            ON s.student_id = e.student_id
        INNER JOIN courses AS c
            ON e.course_id = c.course_id
    """,

    "missing_attendance": """
        SELECT
            s.student_id,
            s.student_name,
            s.department
        FROM students AS s
        LEFT JOIN attendance AS a
            ON s.student_id = a.student_id
        WHERE a.attendance_id IS NULL
    """,

    "unmatched_attendance": """
        SELECT
            a.attendance_id,
            a.student_id,
            a.course_id,
            a.status
        FROM attendance AS a
        LEFT JOIN students AS s
            ON a.student_id = s.student_id
        WHERE s.student_id IS NULL
    """
}


def execute_join(connection, query_name, batch_size=10000):
    """Execute a SQL query and count results in batches."""

    if query_name not in JOIN_QUERIES:
        raise ValueError(f"Unknown query: {query_name}")

    if not isinstance(batch_size, int) or isinstance(batch_size, bool) or batch_size <= 0:
        raise ValueError("Batch size must be a positive integer.")

    cursor = connection.cursor()

    start = time.perf_counter()

    cursor.execute(JOIN_QUERIES[query_name])

    record_count = 0

    while True:
        batch = cursor.fetchmany(batch_size)

        if not batch:
            break

        record_count += len(batch)

    elapsed = time.perf_counter() - start

    return {
        "query_name": query_name,
        "records_returned": record_count,
        "execution_time_seconds": round(elapsed, 4),
        "records_per_second": round(
            record_count / elapsed, 2
        ) if elapsed > 0 else 0
    }


def run_all_joins(connection, batch_size=10000):
    """Execute and measure all available joins."""

    results = {}

    for query_name in JOIN_QUERIES:
        results[query_name] = execute_join(
            connection,
            query_name,
            batch_size
        )

    return results


def get_table_counts(connection):
    """Return record counts for database tables."""

    tables = (
        "students",
        "courses",
        "enrollments",
        "attendance"
    )

    counts = {}
    cursor = connection.cursor()

    for table in tables:
        cursor.execute(f"SELECT COUNT(*) FROM {table}")
        counts[table] = cursor.fetchone()[0]

    return counts


def explain_query(connection, query_name):
    """Inspect the SQL query execution plan."""

    if query_name not in JOIN_QUERIES:
        raise ValueError(f"Unknown query: {query_name}")

    cursor = connection.cursor()

    cursor.execute(
        "EXPLAIN QUERY PLAN " + JOIN_QUERIES[query_name]
    )

    return cursor.fetchall()
