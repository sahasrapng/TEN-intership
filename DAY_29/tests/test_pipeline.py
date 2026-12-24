import json

import pandas as pd
import pytest

from src.data_generator import generate_jobs
from src.validation import validate_jobs
from src.pipeline import run_pipeline


def test_generate_jobs():
    jobs = generate_jobs(100)

    assert len(jobs) == 100
    assert jobs["job_id"].is_unique


def test_required_columns():
    jobs = generate_jobs(100)

    assert validate_jobs(jobs)


def test_empty_dataset():
    with pytest.raises(ValueError):
        validate_jobs(pd.DataFrame())


def test_duplicate_job_ids():
    jobs = generate_jobs(10)
    jobs.loc[1, "job_id"] = jobs.loc[0, "job_id"]

    with pytest.raises(ValueError):
        validate_jobs(jobs)


def test_missing_columns():
    jobs = generate_jobs(10)
    jobs = jobs.drop(columns=["company"])

    with pytest.raises(ValueError):
        validate_jobs(jobs)


def test_invalid_salary():
    jobs = generate_jobs(10)
    jobs.loc[0, "salary_min"] = -100

    with pytest.raises(ValueError):
        validate_jobs(jobs)


def test_max_salary_below_minimum():
    jobs = generate_jobs(10)
    jobs.loc[0, "salary_max"] = 100
    jobs.loc[0, "salary_min"] = 500

    with pytest.raises(ValueError):
        validate_jobs(jobs)


def test_missing_values():
    jobs = generate_jobs(10)
    jobs.loc[0, "title"] = None

    with pytest.raises(ValueError):
        validate_jobs(jobs)


def test_invalid_record_count():
    with pytest.raises(ValueError):
        generate_jobs(0)


def test_pipeline_execution(tmp_path):
    config = {
        "record_count": 100,
        "random_seed": 42,
        "input_file": "data/jobs.csv",
        "output_file": str(tmp_path / "jobs.csv"),
        "performance_file": str(
            tmp_path / "performance.json"
        ),
        "salary_min_limit": 10000,
        "salary_max_limit": 5000000,
        "test_size": 0.2
    }

    config_path = tmp_path / "config.json"

    config_path.write_text(
        json.dumps(config),
        encoding="utf-8"
    )

    jobs, report = run_pipeline(config_path)

    assert len(jobs) == 100
    assert report["total_records"] == 100
    assert report["status"] == "Success"
    assert (tmp_path / "jobs.csv").exists()
    assert (tmp_path / "performance.json").exists()


def test_processed_features():
    jobs = generate_jobs(100)

    assert validate_jobs(jobs)

    assert "average_salary" not in jobs.columns
