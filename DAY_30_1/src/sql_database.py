
import sqlite3
from pathlib import Path


def create_database(database_path):
    path = Path(database_path)
    path.parent.mkdir(parents=True, exist_ok=True)

    connection = sqlite3.connect(str(path))

    connection.execute("PRAGMA foreign_keys = ON")
    connection.execute("PRAGMA journal_mode = WAL")
    connection.execute("PRAGMA synchronous = NORMAL")

    connection.executescript("""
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

    connection.commit()
    return connection
