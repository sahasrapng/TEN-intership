
import pytest
from pathlib import Path

from scraper import validate_url, extract_tables


# Load sample hospital webpage
def load_sample_html():
    file_path = Path(__file__).parent / "sample.html"
    return file_path.read_text(encoding="utf-8")


def test_valid_url():
    assert validate_url("https://example.com") is True


def test_invalid_url():
    with pytest.raises(ValueError):
        validate_url("invalid-url")


def test_empty_url():
    with pytest.raises(ValueError):
        validate_url("")


def test_extract_hospital_table():
    html = load_sample_html()
    tables = extract_tables(html)

    assert len(tables) == 1
    assert len(tables[0]) == 3


def test_doctor_information():
    html = load_sample_html()
    tables = extract_tables(html)

    assert "Doctor" in tables[0].columns
    assert "Department" in tables[0].columns

    assert tables[0].iloc[0]["Doctor"] == "Dr. Ananya"


def test_empty_html():
    with pytest.raises(ValueError):
        extract_tables("")


def test_html_without_tables():
    html = "<html><body><h1>Hospital</h1></body></html>"

    tables = extract_tables(html)

    assert tables == []
