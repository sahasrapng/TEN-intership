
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

    for key in required:
        if key not in config:
            raise ValueError(f"Missing configuration: {key}")

    for key in required[1:6]:
        value = config[key]
        if isinstance(value, bool) or not isinstance(value, int) or value <= 0:
            raise ValueError(f"{key} must be a positive integer")

    if config["benchmark_records"] > config["jobs_records"]:
        raise ValueError("benchmark_records cannot exceed jobs_records")

    if config["benchmark_records"] > config["applications_records"]:
        raise ValueError(
            "benchmark_records cannot exceed applications_records"
        )

    return config


def generate_companies(cursor, count):
    industries = [
        "Technology", "Finance", "Healthcare",
        "Education", "Retail"
    ]

    rows = [
        (i, f"Company {i}", industries[i % len(industries)])
        for i in range(1, count + 1)
    ]

    cursor.executemany(
        """
        INSERT INTO companies (company_id, company_name, industry)
        VALUES (?, ?, ?)
        """,
        rows
    )


def generate_jobs(cursor, config):
    count = config["jobs_records"]
    batch_size = config["batch_size"]

    titles = [
        "Data Analyst", "Data Scientist",
        "Python Developer", "Software Engineer",
        "Business Analyst"
    ]

    locations = [
        "Hyderabad", "Bangalore", "Chennai",
        "Mumbai", "Delhi", "Pune"
    ]

    batch = []

    for job_id in range(1, count + 1):
        company_id = ((job_id - 1) % config["companies_records"]) + 1

        batch.append((
            job_id,
            company_id,
            titles[job_id % len(titles)],
            locations[job_id % len(locations)],
            30000 + (job_id % 15) * 5000
        ))

        if len(batch) >= batch_size:
            cursor.executemany(
                """
                INSERT INTO jobs
                (job_id, company_id, job_title, location, salary)
                VALUES (?, ?, ?, ?, ?)
                """,
                batch
            )
            batch.clear()

    if batch:
        cursor.executemany(
            """
            INSERT INTO jobs
            (job_id, company_id, job_title, location, salary)
            VALUES (?, ?, ?, ?, ?)
            """,
            batch
        )


def generate_applications(cursor, config):
    count = config["applications_records"]
    jobs_count = config["jobs_records"]
    batch_size = config["batch_size"]

    statuses = ["Applied", "Shortlisted", "Rejected", "Selected"]
    batch = []

    for application_id in range(1, count + 1):
        job_id = ((application_id - 1) % jobs_count) + 1

        # Include unmatched applications for outer-join testing.
        if application_id % 100 == 0:
            job_id = jobs_count + application_id

        batch.append((
            application_id,
            job_id,
            f"Applicant {application_id}",
            statuses[application_id % len(statuses)]
        ))

        if len(batch) >= batch_size:
            cursor.executemany(
                """
                INSERT INTO applications
                (application_id, job_id, applicant_name, application_status)
                VALUES (?, ?, ?, ?)
                """,
                batch
            )
            batch.clear()

    if batch:
        cursor.executemany(
            """
            INSERT INTO applications
            (application_id, job_id, applicant_name, application_status)
            VALUES (?, ?, ?, ?)
            """,
            batch
        )


def execute_join_benchmarks(connection, benchmark_records):
    queries = {
        "inner_join": """
            SELECT COUNT(*)
            FROM (
                SELECT j.job_id
                FROM jobs j
                INNER JOIN applications a ON j.job_id = a.job_id
                LIMIT ?
            )
        """,
        "left_join": """
            SELECT COUNT(*)
            FROM (
                SELECT j.job_id
                FROM jobs j
                LEFT JOIN applications a ON j.job_id = a.job_id
                LIMIT ?
            )
        """,
        "right_join": """
            SELECT COUNT(*)
            FROM (
                SELECT a.application_id
                FROM applications a
                LEFT JOIN jobs j ON a.job_id = j.job_id
                LIMIT ?
            )
        """,
        "full_outer_join": """
            SELECT COUNT(*)
            FROM (
                SELECT j.job_id
                FROM jobs j
                FULL OUTER JOIN applications a ON j.job_id = a.job_id
                LIMIT ?
            )
        """
    }

    results = {}

    for name, query in queries.items():
        start = time.perf_counter()

        count = connection.execute(
            query, (benchmark_records,)
        ).fetchone()[0]

        elapsed = time.perf_counter() - start

        results[name] = {
            "result_rows": count,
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
            f"Configuration file not found: {config_path}"
        )

    with config_path.open("r", encoding="utf-8") as file:
        config = json.load(file)

    validate_config(config)

    database_path = Path(config["database"])
    if not database_path.is_absolute():
        database_path = base_dir / database_path

    database_path.parent.mkdir(parents=True, exist_ok=True)

    connection = sqlite3.connect(database_path)

    try:
        connection.execute("PRAGMA foreign_keys = ON")

        cursor = connection.cursor()

        cursor.executescript("""
            CREATE TABLE IF NOT EXISTS companies (
                company_id INTEGER PRIMARY KEY,
                company_name TEXT NOT NULL,
                industry TEXT NOT NULL
            );

            CREATE TABLE IF NOT EXISTS jobs (
                job_id INTEGER PRIMARY KEY,
                company_id INTEGER NOT NULL,
                job_title TEXT NOT NULL,
                location TEXT NOT NULL,
                salary INTEGER NOT NULL,
                FOREIGN KEY (company_id)
                    REFERENCES companies(company_id)
            );

            CREATE TABLE IF NOT EXISTS applications (
                application_id INTEGER PRIMARY KEY,
                job_id INTEGER NOT NULL,
                applicant_name TEXT NOT NULL,
                application_status TEXT NOT NULL
            );

            CREATE INDEX IF NOT EXISTS idx_jobs_company
            ON jobs(company_id);

            CREATE INDEX IF NOT EXISTS idx_applications_job
            ON applications(job_id);

            CREATE INDEX IF NOT EXISTS idx_applications_status
            ON applications(application_status);
        """)

        cursor.execute("DELETE FROM applications")
        cursor.execute("DELETE FROM jobs")
        cursor.execute("DELETE FROM companies")

        start = time.perf_counter()

        generate_companies(cursor, config["companies_records"])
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
            "generation_time_seconds": round(generation_time, 3),
            "benchmark_results": benchmark_results
        }

        report_path = Path(config["performance_file"])
        if not report_path.is_absolute():
            report_path = base_dir / report_path

        report_path.parent.mkdir(parents=True, exist_ok=True)

        with report_path.open("w", encoding="utf-8") as file:
            json.dump(report, file, indent=4)

        print("SQL PIPELINE COMPLETED")
        print(f"Jobs: {config['jobs_records']:,}")
        print(f"Applications: {config['applications_records']:,}")
        print(f"Companies: {config['companies_records']:,}")
        print(f"Generation time: {generation_time:.3f} seconds")
        print(f"Report: {report_path}")

        return report

    finally:
        connection.close()
