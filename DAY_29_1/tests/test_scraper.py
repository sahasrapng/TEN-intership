import pandas as pd
import pytest

from src.scraper import (
    extract_tables,
    validate_url,
    scrape_multiple_urls
)
from src.cleaner import clean_jobs


SAMPLE_HTML = """
<html>
<body>
    <table>
        <tr>
            <th>Job Title</th>
            <th>Company</th>
            <th>Location</th>
        </tr>
        <tr>
            <td>Data Scientist</td>
            <td>TechNova</td>
            <td>Hyderabad</td>
        </tr>
        <tr>
            <td>Python Developer</td>
            <td>Infosys</td>
            <td>Bangalore</td>
        </tr>
    </table>
</body>
</html>
"""


def test_extract_html_tables():
    records = extract_tables(
        SAMPLE_HTML,
        "https://example.com/jobs"
    )

    assert len(records) == 2
    assert records[0]["Job Title"] == "Data Scientist"


def test_table_source_url():
    records = extract_tables(
        SAMPLE_HTML,
        "https://example.com/jobs"
    )

    assert records[0]["source_url"] == "https://example.com/jobs"


def test_empty_html():
    with pytest.raises(ValueError):
        extract_tables("", "https://example.com")


def test_html_without_tables():
    records = extract_tables(
        "<html><body>No tables</body></html>",
        "https://example.com"
    )

    assert records == []


def test_invalid_url():
    with pytest.raises(ValueError):
        validate_url("javascript:alert(1)")


def test_valid_url():
    assert validate_url("https://example.com")


def test_clean_jobs():
    records = [
        {"Job Title": " Data Scientist ", "Company": "TechNova"},
        {"Job Title": "Python Developer", "Company": "Infosys"}
    ]

    df = clean_jobs(records)

    assert len(df) == 2
    assert "job_title" in df.columns
    assert df.iloc[0]["job_title"] == "Data Scientist"


def test_duplicate_records():
    records = [
        {"title": "Developer", "company": "ABC"},
        {"title": "Developer", "company": "ABC"}
    ]

    df = clean_jobs(records)

    assert len(df) == 1


def test_empty_records():
    with pytest.raises(ValueError):
        clean_jobs([])


def test_missing_values():
    records = [
        {"title": "Developer", "company": ""},
        {"title": "Analyst", "company": "ABC"}
    ]

    df = clean_jobs(records)

    assert pd.isna(df.iloc[0]["company"])


def test_record_limit_validation():
    with pytest.raises(ValueError):
        scrape_multiple_urls(
            [],
            record_limit=0
        )


def test_85000_records():
    records = [
        {
            "title": f"Job {i}",
            "company": f"Company {i % 100}"
        }
        for i in range(85000)
    ]

    df = clean_jobs(records)

    assert len(df) == 85000
    assert df["record_id"].is_unique
