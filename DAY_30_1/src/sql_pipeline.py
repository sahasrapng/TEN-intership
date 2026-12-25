import json
import sqlite3
import time
import tracemalloc
from pathlib import Path

from src.sql_database import create_database


COMPANIES = [
    ("Google", "Technology"),
    ("Microsoft", "Technology"),
    ("Amazon", "E-commerce"),
    ("Infosys", "IT Services"),
    ("TCS", "IT Services"),
    ("Accenture", "Consulting"),
    ("Deloitte", "Consulting")
]

TITLES = [
    "Data Analyst",
    "Data Scientist",
    "Python Developer",
    "Software Engineer",
    "Business Analyst"
]

LOCATIONS = [
    "Hyderabad",
    "Bangalore",
    "Chennai",
    "Mumbai",
    "Pune"
]

STATUSES = [
    "Applied",
    "Shortlisted",
    "Rejected",
    "Selected"
]


def validate_config(config):
    required = [
        "database",
        "jobs_records",
        "applications_records",
        "companies_records",
        "benchmark_records",
        "batch_size",
        "performance_file"
    ]

    for key in required:
        if key not in config:
            raise ValueError(f"Missing configuration: {key}")

    for key in [
        "jobs_records",
        "applications_records",
        "companies_records",
        "benchmark_records",
        "batch_size"
    ]:
        if not isinstance(config[key], int) or config[key] <= 0:
            raise ValueError(f"Invalid value for {key}")

    if config["benchmark_records"] > config["applications_records"]:
        raise ValueError("Benchmark exceeds application records")

    if config["companies_records"] < 1:
        raise ValueError("At least one company is required")


def generate_companies(cursor, count):
    industries = [
        "Technology",
        "Finance",
        "Healthcare",
        "Education",
        "Consulting"
    ]

    rows = [
        (
            i,
            f"Company_{i}",
            industries[i % len(industries)]
        )
        for i in range(1, count + 1)
    ]

    cursor.executemany(
        """
        INSERT INTO companies
        (company_id, company_name, industry)
        VALUES (?, ?, ?)
        """,
        rows
    )


def generate_jobs(cursor, config):
    count = config["jobs_records"]
    companies = config["companies_records"]
    batch_size = config["batch_size"]

    for start in range(1, count + 1, batch_size):
        end = min(start + batch_size, count + 1)

        rows = [
            (
                job_id,
                ((job_id - 1) % companies) + 1,
                TITLES[job_id % len(TITLES)],
                LOCATIONS[job_id % len(LOCATIONS)],
                30000 + (job_id % 120000)
            )
            for job_id in range(start, end)
        ]

        cursor.executemany(
            """
            INSERT INTO jobs
            (job_id, company_id, job_title, location, salary)
            VALUES (?, ?, ?, ?, ?)
            """,
            rows
        )


def generate_applications(cursor, config):
    count = config["applications_records"]
    jobs = config["jobs_records"]
    batch_size = config["batch_size"]

    for start in range(1, count + 1, batch_size):
        end = min(start + batch_size, count + 1)

        rows = []

        for application_id in range(start, end):
            job_id = (
                jobs + application_id
                if application_id % 200 == 0
                else ((application_id - 1) % jobs) + 1
            )

            rows.append((
                application_id,
                job_id,
                f"Applicant_{application_id}",
                STATUSES[application_id % len(STATUSES)]
            ))

        cursor.executemany(
            """
            INSERT INTO applications
            (application_id, job_id, applicant_name, application_status)
            VALUES (?, ?, ?, ?)
            """,
            rows
        )


def execute_join_benchmarks(connection, benchmark_records):
    queries = {
        "inner_join": """
            SELECT j.job_id, j.job_title,
                   a.application_id, a.applicant_name
            FROM jobs j
            INNER JOIN applications a
                ON j.job_id = a.job_id
            WHERE a.application_id <= ?
        """,

        "left_outer_join": """
            SELECT j.job_id, j.job_title,
                   a.application_id, a.applicant_name
            FROM jobs j
            LEFT JOIN applications a
                ON j.job_id = a.job_id
                AND a.application_id <= ?
        """,

        "right_outer_join": """
            SELECT j.job_id, j.job_title,
                   a.application_id, a.applicant_name
            FROM applications a
            LEFT JOIN jobs j
                ON a.job_id = j.job_id
            WHERE a.application_id <= ?
        """,

        "full_outer_join": """
            SELECT j.job_id, j.job_title,
                   a.application_id, a.applicant_name
            FROM jobs j
            FULL OUTER JOIN applications a
                ON j.job_id = a.job_id
                AND a.application_id <= ?
        """
    }

    results = {}

    for name, query in queries.items():
        start = time.perf_counter()

        cursor = connection.execute(
            f"SELECT COUNT(*) FROM ({query})",
            (benchmark_records,)
        )

        row_count = cursor.fetchone()[0]
        elapsed = time.perf_counter() - start

        results[name] = {
            "result_rows": row_count,
            "execution_time_seconds": round(elapsed, 4)
        }

    return results


def run_sql_pipeline(config_path="sql_config.json"):
    config_path = Path(config_path)

    if not config_path.exists():
        raise FileNotFoundError(
            f"Configuration not found: {config_path}"
        )

    with config_path.open(encoding="utf-8") as file:
        config = json.load(file)

    validate_config(config)

    tracemalloc.start()
    start_time = time.perf_counter()

    connection = None

    try:
        connection = create_database(config["database"])

        cursor = connection.cursor()

        # Reset existing test data.
        cursor.executescript("""
            DELETE FROM applications;
            DELETE FROM jobs;
            DELETE FROM companies;
        """)

        # Generate large relational datasets.
        generate_companies(
            cursor,
            config["companies_records"]
        )

        generate_jobs(cursor, config)

        generate_applications(cursor, config)

        connection.commit()

        # Execute SQL join benchmarks.
        join_results = execute_join_benchmarks(
            connection,
            config["benchmark_records"]
        )

        total_time = time.perf_counter() - start_time

        _, peak_memory = tracemalloc.get_traced_memory()

        report = {
            "jobs_records": config["jobs_records"],
            "applications_records": config["applications_records"],
            "companies_records": config["companies_records"],
            "benchmark_records": config["benchmark_records"],
            "total_execution_time_seconds": round(
                total_time, 3
            ),
            "peak_traced_memory_mb": round(
                peak_memory / (1024 ** 2), 2
            ),
            "join_results": join_results
        }

        report_path = Path(config["performance_file"])
        report_path.parent.mkdir(
            parents=True, exist_ok=True
        )

        with report_path.open("w", encoding="utf-8") as file:
            json.dump(report, file, indent=4)

        print("\nLEVEL 30 SQL PIPELINE COMPLETED")
        print("=" * 45)

        print(
            f"Jobs: {config['jobs_records']:,}"
        )
        print(
            f"Applications: {config['applications_records']:,}"
        )
        print(
            f"Companies: {config['companies_records']:,}"
        )

        for name, result in join_results.items():
            print(
                f"{name}: "
                f"{result['result_rows']:,} rows | "
                f"{result['execution_time_seconds']} seconds"
            )

        print(
            f"Total execution time: {total_time:.3f} seconds"
        )

        print(
            f"Peak traced memory: "
            f"{peak_memory / (1024 ** 2):.2f} MB"
        )

        print(f"Report saved: {report_path}")

        return report

    finally:
        if connection is not None:
            connection.close()

        tracemalloc.stop()
