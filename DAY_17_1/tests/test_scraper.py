import pytest
from scraper import (
    validate_url,
    extract_tables,
    scrape_portals
)

SAMPLE_HTML = """
<html>
<body>
<table>
    <tr>
        <th>Restaurant</th>
        <th>Delivery Time</th>
        <th>Order Value</th>
    </tr>
    <tr>
        <td>Restaurant A</td>
        <td>25</td>
        <td>350</td>
    </tr>
    <tr>
        <td>Restaurant B</td>
        <td>40</td>
        <td>500</td>
    </tr>
</table>
</body>
</html>
"""


def test_extract_table():
    df = extract_tables(SAMPLE_HTML)

    assert len(df) == 2


def test_extract_headers():
    df = extract_tables(SAMPLE_HTML)

    assert "restaurant" in df.columns
    assert "delivery_time" in df.columns


def test_extract_table_values():
    df = extract_tables(SAMPLE_HTML)

    assert df.iloc[0]["restaurant"] == "Restaurant A"


def test_extract_empty_html():
    df = extract_tables("<html><body></body></html>")

    assert df.empty


def test_extract_missing_cells():
    html = """
    <table>
        <tr><th>Name</th><th>Time</th></tr>
        <tr><td>Restaurant A</td></tr>
    </table>
    """

    df = extract_tables(html)

    assert len(df) == 1
    assert df.iloc[0]["time"] == ""


def test_extract_multiple_tables():
    html = """
    <table>
        <tr><th>Name</th></tr>
        <tr><td>Restaurant A</td></tr>
    </table>

    <table>
        <tr><th>Name</th></tr>
        <tr><td>Restaurant B</td></tr>
    </table>
    """

    df = extract_tables(html)

    assert len(df) == 2


def test_extract_no_data_rows():
    html = """
    <table>
        <tr><th>Name</th></tr>
    </table>
    """

    df = extract_tables(html)

    assert df.empty


def test_extract_source_metadata():
    df = extract_tables(
        SAMPLE_HTML,
        source_url="https://example.com"
    )

    assert "source_url" in df.columns
    assert "table_index" in df.columns
    assert "source_row" in df.columns


def test_invalid_host():
    with pytest.raises(ValueError):
        validate_url(
            "https://example.com",
            ["www.w3schools.com"]
        )


def test_http_rejected():
    with pytest.raises(ValueError):
        validate_url(
            "http://www.w3schools.com",
            ["www.w3schools.com"]
        )


def test_localhost_rejected():
    with pytest.raises(ValueError):
        validate_url(
            "https://localhost",
            ["localhost"]
        )


def test_credentials_rejected():
    with pytest.raises(ValueError):
        validate_url(
            "https://user:password@www.w3schools.com",
            ["www.w3schools.com"]
        )


def test_invalid_record_limit():
    with pytest.raises(ValueError):
        scrape_portals(
            [],
            [],
            max_records=0
        )


def test_scrape_25000_records(monkeypatch):
    html_rows = [
        "<tr><td>Restaurant {}</td><td>25</td></tr>".format(i)
        for i in range(25000)
    ]

    html = """
    <table>
    <tr><th>Restaurant</th><th>Delivery Time</th></tr>
    """ + "".join(html_rows) + "</table>"

    def mock_fetch(*args, **kwargs):
        return html.encode("utf-8")

    monkeypatch.setattr("scraper.fetch_html", mock_fetch)

    df, report = scrape_portals(
        ["https://www.w3schools.com/html/html_tables.asp"],
        ["www.w3schools.com"],
        max_records=25000
    )

    assert len(df) == 25000
    assert report["successful_tables_records"] == 25000
    assert report["scraping_time_seconds"] >= 0


def test_scrape_respects_record_limit(monkeypatch):
    def mock_fetch(*args, **kwargs):
        return SAMPLE_HTML.encode("utf-8")

    monkeypatch.setattr("scraper.fetch_html", mock_fetch)

    df, report = scrape_portals(
        ["https://www.w3schools.com/html/html_tables.asp"],
        ["www.w3schools.com"],
        max_records=1
    )

    assert len(df) == 1
