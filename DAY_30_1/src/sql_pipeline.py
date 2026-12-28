
import json
import time
import tracemalloc
from pathlib import Path

import numpy as np

from src.sql_database import create_database


COMPANY_NAMES = [
    "TechNova",
    "DataWorks",
    "CloudBridge",
    "InnovateLabs",
    "NextGen Systems",
]

LOCATIONS = [
    "Hyderabad",
    "Bangalore",
    "Chennai",
    "Mumbai",
    "Delhi",
]

INDUSTRIES = [
    "Technology",
    "Finance",
    "Healthcare",
    "Education",
    "Retail",
]

JOB_TITLES = [
    "Data Analyst",
    "Data Scientist",
    "Python Developer",
    "Software Engineer",
    "Business Analyst",
]

STATUSES = [
    "Applied",
    "Shortlisted",
    "Rejected",
    "Selected",
]


def insert_in_batches(connection, query, records, batch_size):
    cursor = connection.cursor()

    for start in range(0, len(records), batch_size):
        cursor.executemany(
            query,
            records[start:start + batch_size],
        )

    connection.commit()


def generate_records(config):
    rng = np.random.default_rng(config["random_seed"])

    companies_count = config["companies_count"]
    jobs_count = config["jobs_count"]
    applications_count = config["applications_count"]

    companies = [
        (
            i,
            f"{rng.choice(COMPANY_NAMES)} {i}",
            str(rng.choice(LOCATIONS)),
            str(rng.choice(INDUSTRIES)),
        )
        for i in range(1, companies_count + 1)
    ]

    jobs = [
        (
            i,
            int(rng.integers(1, companies_count + 1)),
            str(rng.choice(JOB_TITLES)),
            str(rng.choice(INDUSTRIES)),
            float(rng.integers(30000, 250001)),
        )
        for i in range(1, jobs_count + 1)
    ]

    applications = [
        (
            i,
            int(rng.integers(1, jobs_count + 1)),
            f"Applicant {i}",
            str(rng.choice(STATUSES)),
            f"2026-{int(rng.integers(1, 13)):02d}-{int(rng.integers(1, 29)):02d}",
        )
        for i in range(1, applications_count + 1)
    ]

    return companies, jobs, applications


def execute_join_benchmarks(connection, benchmark_records):
    queries = {
        "inner_join": """
            SELECT j.job_id, j.job_title, c.company_name
            FROM jobs j
            INNER JOIN companies c
                ON j.company_id = c.company_id
            LIMIT ?
        """,
        "left_join": """
            SELECT j.job_id, a.application_id
            FROM jobs j
            LEFT JOIN applications a
                ON j.job_id = a.job_id
            LIMIT ?
        """,
        "right_join": """
            SELECT c.company_id, j.job_id
            FROM jobs j
            RIGHT JOIN companies c
                ON j.company_id = c.company_id
            LIMIT ?
        """,
        "full_outer_join": """
            SELECT j.job_id, a.application_id
            FROM jobs j
            FULL OUTER JOIN applications a
                ON j.job_id = a.job_id
            LIMIT ?
        """,
        "grouped_join": """
            SELECT j.job_id, COUNT(a.application_id)
            FROM jobs j
            LEFT JOIN applications a
                ON j.job_id = a.job_id
            GROUP BY j.job_id
            LIMIT ?
        """,
    }

    results = {}

    for name, query in queries.items():
        start = time.perf_counter()

        cursor = connection.execute(
            query,
            (benchmark_records,),
        )

        rows = cursor.fetchall()

        elapsed = time.perf_counter() - start

        results[name] = {
            "rows_returned": len(rows),
            "execution_time_seconds": round(elapsed, 4),
        }

    return results


def run_sql_pipeline(config):
    required = [
        "database_file",
        "jobs_count",
        "applications_count",
        "companies_count",
        "benchmark_records",
        "batch_size",
        "random_seed",
        "performance_file",
    ]

    for key in required:
        if key not in config:
            raise ValueError(f"Missing configuration: {key}")

    for key in [
        "jobs_count",
        "applications_count",
        "companies_count",
        "benchmark_records",
        "batch_size",
    ]:
        value = config[key]

        if isinstance(value, bool) or not isinstance(value, int) or value <= 0:
            raise ValueError(f"{key} must be a positive integer")

    if config["benchmark_records"] > config["jobs_count"]:
        raise ValueError(
            "benchmark_records cannot exceed jobs_count"
        )

    output_path = Path(config["performance_file"])
    output_path.parent.mkdir(parents=True, exist_ok=True)

    total_start = time.perf_counter()
    tracemalloc.start()

    connection = None

    try:
        connection = create_database(config)

        generation_start = time.perf_counter()

        companies, jobs, applications = generate_records(config)

        generation_time = time.perf_counter() - generation_start

        insertion_start = time.perf_counter()

        insert_in_batches(
            connection,
            "INSERT INTO companies VALUES (?, ?, ?, ?)",
            companies,
            config["batch_size"],
        )

        insert_in_batches(
            connection,
            "INSERT INTO jobs VALUES (?, ?, ?, ?, ?)",
            jobs,
            config["batch_size"],
        )

        insert_in_batches(
            connection,
            "INSERT INTO applications VALUES (?, ?, ?, ?, ?)",
            applications,
            config["batch_size"],
        )

        insertion_time = time.perf_counter() - insertion_start

        join_start = time.perf_counter()

        join_results = execute_join_benchmarks(
            connection,
            config["benchmark_records"],
        )

        join_time = time.perf_counter() - join_start

        total_time = time.perf_counter() - total_start

        current_memory, peak_memory = tracemalloc.get_traced_memory()

        report = {
            "companies_processed": config["companies_count"],
            "jobs_processed": config["jobs_count"],
            "applications_processed": config["applications_count"],
            "benchmark_records": config["benchmark_records"],
            "generation_time_seconds": round(generation_time, 4),
            "insertion_time_seconds": round(insertion_time, 4),
            "join_benchmark_time_seconds": round(join_time, 4),
            "total_execution_time_seconds": round(total_time, 4),
            "current_memory_mb": round(current_memory / 1024**2, 2),
            "peak_memory_mb": round(peak_memory / 1024**2, 2),
            "join_results": join_results,
        }

        output_path.write_text(
            json.dumps(report, indent=4),
            encoding="utf-8",
        )

        print(json.dumps(report, indent=4))

        return report

    finally:
        if connection is not None:
            connection.close()

        if tracemalloc.is_tracing():
            tracemalloc.stop()
