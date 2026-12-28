
import sqlite3
from pathlib import Path


def create_database(config):
    database_path = Path(config["database_file"])
    database_path.parent.mkdir(parents=True, exist_ok=True)

    connection = sqlite3.connect(database_path)

    connection.execute("PRAGMA foreign_keys = ON")
    connection.execute("PRAGMA journal_mode = WAL")

    connection.executescript("""
        DROP TABLE IF EXISTS applications;
        DROP TABLE IF EXISTS jobs;
        DROP TABLE IF EXISTS companies;

        CREATE TABLE companies (
            company_id INTEGER PRIMARY KEY,
            company_name TEXT NOT NULL,
            location TEXT NOT NULL,
            industry TEXT NOT NULL
        );

        CREATE TABLE jobs (
            job_id INTEGER PRIMARY KEY,
            company_id INTEGER NOT NULL,
            job_title TEXT NOT NULL,
            category TEXT NOT NULL,
            salary REAL NOT NULL,
            FOREIGN KEY (company_id)
                REFERENCES companies(company_id)
        );

        CREATE TABLE applications (
            application_id INTEGER PRIMARY KEY,
            job_id INTEGER NOT NULL,
            applicant_name TEXT NOT NULL,
            status TEXT NOT NULL,
            application_date TEXT NOT NULL,
            FOREIGN KEY (job_id)
                REFERENCES jobs(job_id)
        );

        CREATE INDEX idx_jobs_company_id
            ON jobs(company_id);

        CREATE INDEX idx_applications_job_id
            ON applications(job_id);

        CREATE INDEX idx_applications_status
            ON applications(status);
    """)

    return connection
