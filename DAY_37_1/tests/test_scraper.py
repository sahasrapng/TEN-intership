import pytest

from src.scraper import (
    extract_html_tables,
    validate_public_url
)


SAMPLE_HTML = """
<html>
<body>
<table>
    <tr><th>Movie</th><th>Year</th></tr>
    <tr><td>Example Film</td><td>2024</td></tr>
    <tr><td>Another Film</td><td>2023</td></tr>
</table>
</body>
</html>
"""


def test_extract_structural_table():
    tables = extract_html_tables(SAMPLE_HTML)

    assert len(tables) == 1
    assert len(tables[0]) == 2
    assert tables[0].iloc[0]["Movie"] == "Example Film"


def test_table_row_limit():
    tables = extract_html_tables(SAMPLE_HTML, max_rows=1)

    assert len(tables[0]) == 1


def test_empty_html():
    with pytest.raises(ValueError):
        extract_html_tables("")


def test_invalid_url():
    with pytest.raises(ValueError):
        validate_public_url("not-a-url")


def test_valid_https_url():
    assert validate_public_url("https://example.com") is True
