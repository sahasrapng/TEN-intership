import pandas as pd
import pytest

from src.data_generator import generate_dirty_jobs
from src.cleaner import inspect_dataset, clean_dataset


def test_generate_dataset():
    df = generate_dirty_jobs(1000)

    assert len(df) == 1000
    assert "job_id" in df.columns
    assert "salary_min" in df.columns


def test_90000_records():
    df = generate_dirty_jobs(90000)

    assert len(df) == 90000
    assert len(df.columns) == 10


def test_missing_values_generated():
    df = generate_dirty_jobs(1000)

    assert df.isnull().sum().sum() > 0


def test_duplicate_detection():
    df = generate_dirty_jobs(
        1000, duplicate_ratio=0.05
    )

    report = inspect_dataset(df)

    assert report["duplicate_records"] > 0


def test_standard_deviation():
    df = pd.DataFrame({
        "job_id": [1, 2, 3],
        "title": ["A", "B", "C"],
        "company": ["X", "Y", "Z"],
        "location": ["Delhi", "Pune", "Mumbai"],
        "employment_type": ["Full-Time"] * 3,
        "salary_min": [10000, 20000, 30000],
        "salary_max": [20000, 30000, 40000],
        "experience_years": [1, 2, 3],
        "posted_days_ago": [2, 4, 6],
        "remote": [True, False, True]
    })

    report = inspect_dataset(df)

    assert report["standard_deviation"]["salary_min"] > 0


def test_forward_backward_fill():
    df = generate_dirty_jobs(1000)

    result = clean_dataset(
        df,
        ["location", "employment_type", "remote"]
    )

    for column in [
        "location",
        "employment_type",
        "remote"
    ]:
        assert result[column].isnull().sum() == 0


def test_duplicate_removal():
    df = generate_dirty_jobs(
        1000, duplicate_ratio=0.05
    )

    result = clean_dataset(
        df,
        ["location", "employment_type", "remote"]
    )

    assert result["job_id"].is_unique


def test_invalid_experience():
    df = generate_dirty_jobs(1000)

    result = clean_dataset(
        df,
        ["location", "employment_type", "remote"]
    )

    valid = result["experience_years"].dropna()

    assert (valid >= 0).all()
    assert (valid <= 40).all()


def test_invalid_fill_column():
    df = generate_dirty_jobs(100)

    with pytest.raises(ValueError):
        clean_dataset(df, ["invalid_column"])


def test_missing_job_id():
    df = generate_dirty_jobs(100)
    df = df.drop(columns=["job_id"])

    with pytest.raises(ValueError):
        clean_dataset(df, [])


def test_empty_dataframe():
    df = generate_dirty_jobs(100).iloc[0:0]

    result = clean_dataset(
        df,
        ["location", "employment_type", "remote"]
    )

    assert len(result) == 0


def test_invalid_record_count():
    with pytest.raises(ValueError):
        generate_dirty_jobs(0)


def test_invalid_missing_ratio():
    with pytest.raises(ValueError):
        generate_dirty_jobs(100, missing_ratio=1.5)
