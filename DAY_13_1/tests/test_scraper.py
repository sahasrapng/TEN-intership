
import pytest

from parser import extract_tables
from scraper import scrape_urls


@pytest.fixture
def sample_html():
    return """
    <html>
      <body>
        <table>
          <tr>
            <th>Product</th>
            <th>Price</th>
          </tr>
          <tr>
            <td>Laptop</td>
            <td>50000</td>
          </tr>
          <tr>
            <td>Phone</td>
            <td>20000</td>
          </tr>
        </table>
      </body>
    </html>
    """


def test_extract_table(sample_html):
    result = extract_tables(sample_html)

    assert len(result) == 2
    assert result[0]["Product"] == "Laptop"


def test_empty_html():
    with pytest.raises(ValueError):
        extract_tables("")
def test_html_without_tables():
    result = extract_tables("<html><body>No tables</body></html>")
    assert result == []

def test_multiple_tables():
    html = """
    <table>
      <tr><th>Name</th></tr>
      <tr><td>Product A</td></tr>
    </table>
    <table>
      <tr><th>Name</th></tr>
      <tr><td>Product B</td></tr>
    </table>
    """

    result = extract_tables(html)

    assert len(result) == 2


def test_scrape_record_limit(monkeypatch):
    def fake_fetch(url, user_agent, timeout):
        return """
        <table>
          <tr><th>Product</th></tr>
          <tr><td>Product A</td></tr>
          <tr><td>Product B</td></tr>
          <tr><td>Product C</td></tr>
        </table>
        """

    monkeypatch.setattr("scraper.fetch_page", fake_fetch)
    monkeypatch.setattr("scraper.time.sleep", lambda delay: None)

    settings = {
        "max_records": 2,
        "user_agent": "TestBot",
        "timeout": 10,
        "request_delay": 0
    }

    result = scrape_urls(
        ["https://example.com"],
        settings
    )

    assert len(result) == 2


def test_source_url_added(monkeypatch):
    def fake_fetch(url, user_agent, timeout):
        return """
        <table>
          <tr><th>Product</th></tr>
          <tr><td>Laptop</td></tr>
        </table>
        """

    monkeypatch.setattr("scraper.fetch_page", fake_fetch)

    settings = {
        "max_records": 10,
        "user_agent": "TestBot",
        "timeout": 10,
        "request_delay": 0
    }

    result = scrape_urls(
        ["https://example.com"],
        settings
    )

    assert result[0]["source_url"] == "https://example.com"


def test_missing_table_headers():
    html = """
    <table>
      <tr><td>Laptop</td><td>50000</td></tr>
    </table>
    """

    assert extract_tables(html) == []
