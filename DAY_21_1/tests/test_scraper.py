
"""Tests for BeautifulSoup public portal scraping."""

from unittest.mock import Mock, patch

import pandas as pd
import pytest
import requests

from scraper import (
    validate_public_url,
    extract_html_tables,
    fetch_html,
    scrape_public_tables,
    save_scraped_tables
)


SAMPLE_HTML = """
<html>
<body>
    <table>
        <thead>
            <tr>
                <th>Student ID</th>
                <th>Department</th>
                <th>Status</th>
            </tr>
        </thead>
        <tbody>
            <tr>
                <td>1001</td>
                <td>CSE</td>
                <td>Present</td>
            </tr>
            <tr>
                <td>1002</td>
                <td>ECE</td>
                <td>Absent</td>
            </tr>
        </tbody>
    </table>
</body>
</html>
"""


def test_valid_public_url():
    with patch("scraper.socket.getaddrinfo") as mock_dns:
        mock_dns.return_value = [
            (
                2,
                1,
                6,
                "",
                ("93.184.216.34", 0)
            )
        ]

        assert validate_public_url(
            "https://example.com",
            ["example.com"]
        )


def test_http_url_rejected():
    with pytest.raises(ValueError):
        validate_public_url(
            "http://example.com",
            ["example.com"]
        )


def test_unapproved_domain_rejected():
    with patch("scraper.socket.getaddrinfo") as mock_dns:
        mock_dns.return_value = [
            (2, 1, 6, "", ("93.184.216.34", 0))
        ]

        with pytest.raises(ValueError):
            validate_public_url(
                "https://example.com",
                ["other.com"]
            )


def test_private_ip_rejected():
    with patch("scraper.socket.getaddrinfo") as mock_dns:
        mock_dns.return_value = [
            (2, 1, 6, "", ("127.0.0.1", 0))
        ]

        with pytest.raises(ValueError):
            validate_public_url(
                "https://example.com",
                ["example.com"]
            )


def test_empty_url():
    with pytest.raises(ValueError):
        validate_public_url("", ["example.com"])


def test_extract_html_tables():
    tables = extract_html_tables(SAMPLE_HTML)

    assert len(tables) == 1
    assert tables[0]["row_count"] == 2
    assert "Student ID" in tables[0]["columns"]


def test_extract_table_values():
    tables = extract_html_tables(SAMPLE_HTML)

    dataframe = tables[0]["data"]

    assert dataframe.iloc[0]["Student ID"] == "1001"
    assert dataframe.iloc[1]["Status"] == "Absent"


def test_empty_html():
    with pytest.raises(ValueError):
        extract_html_tables("")


def test_html_without_tables():
    assert extract_html_tables(
        "<html><body><p>No table</p></body></html>"
    ) == []


def test_table_without_headers():
    html = """
    <table>
        <tr><td>1001</td><td>CSE</td></tr>
        <tr><td>1002</td><td>ECE</td></tr>
    </table>
    """

    tables = extract_html_tables(html)

    assert len(tables) == 1
    assert tables[0]["columns"] == ["column_1", "column_2"]


def test_inconsistent_row_width():
    html = """
    <table>
        <tr><th>ID</th><th>Name</th></tr>
        <tr><td>1</td><td>A</td></tr>
        <tr><td>2</td><td>B</td><td>Extra</td></tr>
    </table>
    """

    tables = extract_html_tables(html)

    assert len(tables) == 1
    assert len(tables[0]["columns"]) == 3
    assert tables[0]["data"].iloc[0, 2] == ""


@patch("scraper.requests.get")
@patch("scraper.validate_public_url")
def test_fetch_html(mock_validate, mock_get):
    response = Mock()
    response.status_code = 200
    response.headers = {"Content-Type": "text/html"}
    response.encoding = "utf-8"
    response.iter_content.return_value = [SAMPLE_HTML.encode()]

    mock_get.return_value = response

    html = fetch_html(
        "https://example.com",
        ["example.com"]
    )

    assert "Student ID" in html
    mock_validate.assert_called_once()
    response.close.assert_called_once()


@patch("scraper.requests.get")
@patch("scraper.validate_public_url")
def test_fetch_html_http_error(mock_validate, mock_get):
    response = Mock()
    response.status_code = 404
    response.close.return_value = None

    mock_get.return_value = response

    with pytest.raises(requests.HTTPError):
        fetch_html(
            "https://example.com",
            ["example.com"]
        )

    response.close.assert_called_once()


@patch("scraper.fetch_html")
def test_scrape_public_tables(mock_fetch):
    mock_fetch.return_value = SAMPLE_HTML

    result = scrape_public_tables(
        ["https://example.com"],
        ["example.com"]
    )

    assert result["total_tables"] == 1
    assert result["total_scraped_rows"] == 2
    assert result["errors"] == []


@patch("scraper.fetch_html")
def test_scraping_network_error(mock_fetch):
    mock_fetch.side_effect = requests.ConnectionError(
        "Connection failed"
    )

    result = scrape_public_tables(
        ["https://example.com"],
        ["example.com"]
    )

    assert result["total_tables"] == 0
    assert len(result["errors"]) == 1


def test_save_scraped_tables(tmp_path):
    dataframe = pd.DataFrame({
        "Student ID": ["1001", "1002"],
        "Department": ["CSE", "ECE"]
    })

    results = {
        "tables": [
            {
                "source_url": "https://example.com",
                "row_count": 2,
                "data": dataframe
            }
        ]
    }

    saved = save_scraped_tables(
        results,
        tmp_path
    )

    assert len(saved) == 1
    assert (tmp_path / "scraped_table_1.csv").exists()


def test_save_empty_tables(tmp_path):
    saved = save_scraped_tables(
        {"tables": []},
        tmp_path
    )

    assert saved == []
