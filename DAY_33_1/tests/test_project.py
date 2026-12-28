
import pandas as pd
import pytest

from unittest.mock import patch, Mock

from src.data_generator import generate_bookings
from src.validation import validate_bookings
from src.scraper import scrape_tables
from main import load_config


def test_generate_105000_records():
    df = generate_bookings(105000)
    assert len(df) == 105000


def test_reproducible_data():
    first = generate_bookings(100, 42)
    second = generate_bookings(100, 42)
    pd.testing.assert_frame_equal(first, second)


@pytest.mark.parametrize("count", [0, -1, 1.5, True])
def test_invalid_record_count(count):
    with pytest.raises(ValueError):
        generate_bookings(count)


def test_validation_success():
    assert validate_bookings(generate_bookings(100)) is True


def test_duplicate_booking_id():
    df = generate_bookings(100)
    df.loc[1, "booking_id"] = df.loc[0, "booking_id"]

    with pytest.raises(ValueError):
        validate_bookings(df)


def test_negative_ticket_price():
    df = generate_bookings(100)
    df.loc[0, "ticket_price"] = -10

    with pytest.raises(ValueError):
        validate_bookings(df)


def test_invalid_revenue():
    df = generate_bookings(100)
    df.loc[0, "revenue"] = float("inf")

    with pytest.raises(ValueError):
        validate_bookings(df)


def test_missing_column():
    df = generate_bookings(100).drop(columns=["city"])

    with pytest.raises(ValueError):
        validate_bookings(df)


def test_hire_data_is_not_empty():
    df = generate_bookings(100)
    assert not df.empty


@patch("src.scraper.requests.get")
def test_scraper_extracts_html_table(mock_get):
    response = Mock()
    response.text = """
    <html>
      <table>
        <tr><th>Event</th><th>City</th></tr>
        <tr><td>Music Festival</td><td>Vizag</td></tr>
      </table>
    </html>
    """
    response.raise_for_status.return_value = None
    mock_get.return_value = response

    result = scrape_tables(
        ["https://example.com/events"],
        delay=0
    )

    assert len(result) == 1
    assert result.iloc[0]["raw_row"] == "Music Festival | Vizag"


def test_scraper_rejects_invalid_url():
    with pytest.raises(ValueError):
        scrape_tables(["invalid-url"])


def test_config_rejects_missing_file():
    with pytest.raises(FileNotFoundError):
        load_config("missing_config.json")
