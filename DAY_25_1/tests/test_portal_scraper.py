
import requests
import pytest

from src.portal_scraper import (
    ScraperError,
    parse_html_tables,
    scrape_public_tables,
    validate_url,
)


SAMPLE_HTML = """
<html>
<body>
<table>
<thead>
<tr><th>Date</th><th>Category</th><th>Amount</th></tr>
</thead>
<tbody>
<tr><td>2026-01-01</td><td>Food</td><td>250</td></tr>
<tr><td>2026-01-02</td><td>Travel</td><td>500</td></tr>
</tbody>
</table>
</body>
</html>
"""


def test_extract_table_rows():
    records = parse_html_tables(
        SAMPLE_HTML,
        "https://example.com/data",
    )

    assert len(records) == 2
    assert records[0]["Category"] == "Food"
    assert records[1]["Amount"] == "500"


def test_source_metadata():
    records = parse_html_tables(
        SAMPLE_HTML,
        "https://example.com/data",
    )

    assert records[0]["source_url"] == "https://example.com/data"
    assert records[0]["table_index"] == 0
    assert records[0]["row_index"] == 0


def test_record_limit():
    records = parse_html_tables(
        SAMPLE_HTML,
        "https://example.com/data",
        max_records=1,
    )

    assert len(records) == 1


def test_no_tables():
    assert parse_html_tables(
        "<html><body>No tables</body></html>",
        "https://example.com",
    ) == []


def test_duplicate_headers():
    html = """
    <table>
      <tr><th>Amount</th><th>Amount</th></tr>
      <tr><td>100</td><td>200</td></tr>
    </table>
    """

    records = parse_html_tables(html, "https://example.com")

    assert records[0]["Amount"] == "100"
    assert records[0]["Amount_2"] == "200"


def test_invalid_html():
    with pytest.raises(ScraperError):
        parse_html_tables(None, "https://example.com")


def test_invalid_record_limit():
    with pytest.raises(ScraperError):
        parse_html_tables(SAMPLE_HTML, "https://example.com", 0)


def test_allowlisted_domain():
    result = validate_url(
        "https://data.example.com/report",
        ["example.com"],
    )

    assert result == "https://data.example.com/report"


@pytest.mark.parametrize(
    "url",
    [
        "ftp://example.com/data",
        "https://notexample.com/data",
        "https://example.com.evil.org/data",
        "javascript:alert(1)",
        "",
    ],
)
def test_invalid_urls(url):
    with pytest.raises(ScraperError):
        validate_url(url, ["example.com"])


def test_private_ip_rejected():
    with pytest.raises(ScraperError):
        validate_url("http://127.0.0.1/data", ["127.0.0.1"])


def test_empty_allowlist_rejected():
    with pytest.raises(ScraperError):
        validate_url("https://example.com", [])


class MockResponse:
    def __init__(self, text, status_code=200):
        self.text = text
        self.status_code = status_code

    def raise_for_status(self):
        if self.status_code >= 400:
            raise requests.HTTPError(
                f"HTTP {self.status_code}"
            )


class MockSession:
    def __init__(self, response=None, error=None):
        self.response = response or MockResponse(SAMPLE_HTML)
        self.error = error

    def get(self, url, **kwargs):
        if self.error:
            raise self.error

        return self.response

    def close(self):
        pass


def test_scrape_with_mock_session():
    records, errors, elapsed = scrape_public_tables(
        urls=["https://example.com/data"],
        allowed_domains=["example.com"],
        max_records=65000,
        delay=0,
        respect_robots=False,
        session=MockSession(),
    )

    assert len(records) == 2
    assert errors == []
    assert elapsed >= 0


def test_global_record_limit():
    records, errors, elapsed = scrape_public_tables(
        urls=[
            "https://example.com/page1",
            "https://example.com/page2",
        ],
        allowed_domains=["example.com"],
        max_records=1,
        delay=0,
        respect_robots=False,
        session=MockSession(),
    )

    assert len(records) == 1


def test_http_timeout_recorded():
    records, errors, elapsed = scrape_public_tables(
        urls=["https://example.com/data"],
        allowed_domains=["example.com"],
        delay=0,
        respect_robots=False,
        session=MockSession(
            error=requests.Timeout("Request timed out")
        ),
    )

    assert records == []
    assert len(errors) == 1
    assert "timed out" in errors[0]["error"].lower()


def test_invalid_url_rejected_before_request():
    with pytest.raises(ScraperError):
        scrape_public_tables(
            urls=["https://evil.com/data"],
            allowed_domains=["example.com"],
        )


def test_invalid_timeout():
    with pytest.raises(ScraperError):
        scrape_public_tables(
            urls=[],
            allowed_domains=["example.com"],
            timeout=0,
        )


def test_redirect_not_followed():
    response = MockResponse("", status_code=302)

    records, errors, elapsed = scrape_public_tables(
        urls=["https://example.com/data"],
        allowed_domains=["example.com"],
        delay=0,
        respect_robots=False,
        session=MockSession(response=response),
    )

    assert records == []
    assert len(errors) == 1
    assert "redirect refused" in errors[0]["error"].lower()
