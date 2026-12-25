
import json
import sqlite3
import time
from pathlib import Path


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

    if not isinstance(config, dict):
        raise ValueError("Configuration must be a dictionary")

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
        value = config[key]

        if isinstance(value, bool) or not isinstance(value, int):
            raise ValueError(f"{key} must be an integer")

        if value <= 0:
            raise ValueError(f"{key} must be positive")

    if config["benchmark_records"] > config["applications_records"]:
        raise ValueError(
            "Benchmark records cannot exceed application records"
        )

    if config["benchmark_records"] > config["jobs_records"]:
        raise ValueError(
            "Benchmark records cannot exceed job records"
        )

    return True


def _columns(cursor, table):
    cursor.execute(f"PRAGMA table_info({table})")
    return [row[1] for row in cursor.fetchall()]


def _insert_records(cursor, table, records):
    if not records:
        return

    columns = list(records[0].keys())
    placeholders = ", ".join(["?"] * len(columns))
    column_names = ", ".join(columns)

    query = (
        f"INSERT INTO {table} ({column_names}) "
        f"VALUES ({placeholders})"
    )

    cursor.executemany(
        query,
        [
            tuple(record[column] for column in columns)
            for record in records
        ]
    )


def generate_companies(cursor, count):
    columns = _columns(cursor, "companies")

    records = []

    for company_id in range(1, count + 1):
        values = {}

        for column in columns:
            name = column.lower()

            if name in ("company_id", "id"):
                values[column] = company_id
            elif "name" in name:
                values[column] = f"Company {company_id}"
            elif "industry" in name:
                values[column] = [
                    "Technology", "Finance", "Healthcare",
                    "Education", "Retail"
                ][company_id % 5]
            elif "location" in name or "city" in name:
                values[column] = [
                    "Hyderabad", "Bangalore", "Chennai",
                    "Mumbai", "Delhi"
                ][company_id % 5]
            elif "website" in name:
                values[column] = f"https://company{company_id}.example"
            elif "email" in name:
                values[column] = f"hr{company_id}@example.com"
            else:
                values[column] = f"Company data {company_id}"

        records.append(values)

    _insert_records(cursor, "companies", records)

    cursor.execute("""
        CREATE INDEX IF NOT EXISTS idx_jobs_company
        ON jobs(company_id)
    """)


def generate_jobs(cursor, config):
    count = config["jobs_records"]
    companies = config["companies_records"]
    batch_size = config["batch_size"]

    columns = _columns(cursor, "jobs")

    batch = []

    for job_id in range(1, count + 1):
        company_id = ((job_id - 1) % companies) + 1
        values = {}

        for column in columns:
            name = column.lower()

            if name in ("job_id", "id"):
                values[column] = job_id
            elif name == "company_id":
                values[column] = company_id
            elif "title" in name or "position" in name:
                values[column] = [
                    "Data Analyst",
                    "Data Scientist",
                    "Python Developer",
                    "Software Engineer",
                    "Business Analyst"
                ][job_id % 5]
            elif "location" in name or "city" in name:
                values[column] = [
                    "Hyderabad", "Bangalore", "Chennai",
                    "Mumbai", "Delhi"
                ][job_id % 5]
            elif "salary" in name:
                values[column] = 30000 + (job_id % 10) * 5000
            elif "description" in name:
                values[column] = f"Job description {job_id}"
            elif "status" in name:
                values[column] = "Active"
            elif "date" in name:
                values[column] = "2026-01-01"
            else:
                values[column] = f"Job data {job_id}"

        batch.append(values)

        if len(batch) >= batch_size:
            _insert_records(cursor, "jobs", batch)
            batch.clear()

    if batch:
        _insert_records(cursor, "jobs", batch)

    cursor.execute("""
        CREATE INDEX IF NOT EXISTS idx_jobs_company
        ON jobs(company_id)
    """)


def generate_applications(cursor, config):
    count = config["applications_records"]
    jobs = config["jobs_records"]
    batch_size = config["batch_size"]

    columns = _columns(cursor, "applications")

    batch = []

    for application_id in range(1, count + 1):
        job_id = ((application_id - 1) % jobs) + 1

        # Deliberately create unmatched applications for join testing.
        if application_id % 200 == 0 or job_id % 100 == 0:
            job_id = jobs + application_id

        values = {}

        for column in columns:
            name = column.lower()

            if name in ("application_id", "id"):
                values[column] = application_id
            elif name == "job_id":
                values[column] = job_id
            elif "name" in name:
                values[column] = f"Applicant {application_id}"
            elif "email" in name:
                values[column] = f"applicant{application_id}@example.com"
            elif "status" in name:
                values[column] = [
                    "Pending", "Accepted", "Rejected"
                ][application_id % 3]
            elif "date" in name:
                values[column] = "2026-01-15"
            else:
                values[column] = f"Application data {application_id}"

        batch.append(values)

        if len(batch) >= batch_size:
            _insert_records(cursor, "applications", batch)
            batch.clear()

    if batch:
        _insert_records(cursor, "applications", batch)

    cursor.execute("""
        CREATE INDEX IF NOT EXISTS idx_applications_job
        ON applications(job_id)
    """)


def execute_join_benchmarks(connection, benchmark_records):
    queries = {
        "inner_join": """
            SELECT COUNT(*)
            FROM jobs j
            INNER JOIN applications a
            ON j.job_id = a.job_id
            WHERE a.application_id <= ?
        """,

        "left_join": """
            SELECT COUNT(*)
            FROM jobs j
            LEFT JOIN applications a
            ON j.job_id = a.job_id
            AND a.application_id <= ?
        """,

        "right_join": """
            SELECT COUNT(*)
            FROM applications a
            LEFT JOIN jobs j
            ON a.job_id = j.job_id
            WHERE a.application_id <= ?
        """,

        "full_outer_join": """
            SELECT COUNT(*)
            FROM jobs j
            FULL OUTER JOIN applications a
            ON j.job_id = a.job_id
            AND a.application_id <= ?
        """
    }

    results = {}

    for name, query in queries.items():
        start = time.perf_counter()

        result = connection.execute(
            query, (benchmark_records,)
        ).fetchone()[0]

        elapsed = time.perf_counter() - start

        results[name] = {
            "result_rows": int(result),
            "execution_time_seconds": round(elapsed, 6)
        }

    return results


def run_sql_pipeline(config_path="sql_config.json"):
    base_dir = Path(__file__).resolve().parent.parent

    config_path = Path(config_path)

    if not config_path.is_absolute():
        config_path = base_dir / config_path

    if not config_path.exists():
        raise FileNotFoundError(
            f"Configuration not found: {config_path}"
        )

    with config_path.open("r", encoding="utf-8") as file:
        config = json.load(file)

    validate_config(config)

    database_path = base_dir / config["database"]
    database_path.parent.mkdir(parents=True, exist_ok=True)

    from src.sql_database import create_database

    connection = create_database(database_path)

    try:
        cursor = connection.cursor()

        cursor.execute("DELETE FROM applications")
        cursor.execute("DELETE FROM jobs")
        cursor.execute("DELETE FROM companies")

        start = time.perf_counter()

        generate_companies(
            cursor, config["companies_records"]
        )

        generate_jobs(cursor, config)
        generate_applications(cursor, config)

        connection.commit()

        generation_time = time.perf_counter() - start

        benchmark_results = execute_join_benchmarks(
            connection,
            config["benchmark_records"]
        )

        report = {
            "jobs_records": config["jobs_records"],
            "applications_records": config["applications_records"],
            "companies_records": config["companies_records"],
            "benchmark_records": config["benchmark_records"],
            "generation_time_seconds": round(generation_time, 3),
            "total_execution_time_seconds": round(
                time.perf_counter() - start, 3
            ),
            "join_benchmarks": benchmark_results
        }

        report_path = base_dir / config["performance_file"]
        report_path.parent.mkdir(parents=True, exist_ok=True)

        with report_path.open("w", encoding="utf-8") as file:
            json.dump(report, file, indent=4)

        print("SQL PIPELINE COMPLETED")
        print("=" * 40)
        print(f"Jobs: {config['jobs_records']:,}")
        print(f"Applications: {config['applications_records']:,}")
        print(f"Companies: {config['companies_records']:,}")
        print(f"Report: {report_path}")

        return report

    finally:
        connection.close()
