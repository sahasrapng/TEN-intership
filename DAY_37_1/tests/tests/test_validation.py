import pytest

from src.validation import validate_config


VALID_CONFIG = {
    "record_count": 125000,
    "random_seed": 42,
    "output_file": "data/movies.csv",
    "performance_file": "reports/performance.json",
    "scrape_enabled": False,
    "scrape_url": "https://example.com",
    "scrape_output_dir": "data/scraped_tables",
    "request_timeout": 15,
    "max_scraped_rows": 5000,
    "user_agent": "MovieResearchBot/1.0"
}


def test_valid_config():
    assert validate_config(VALID_CONFIG) is True


def test_missing_key():
    config = VALID_CONFIG.copy()
    del config["record_count"]

    with pytest.raises(ValueError):
        validate_config(config)


def test_zero_record_count():
    config = VALID_CONFIG.copy()
    config["record_count"] = 0

    with pytest.raises(ValueError):
        validate_config(config)


def test_negative_timeout():
    config = VALID_CONFIG.copy()
    config["request_timeout"] = -1

    with pytest.raises(ValueError):
        validate_config(config)


def test_invalid_scrape_flag():
    config = VALID_CONFIG.copy()
    config["scrape_enabled"] = "yes"

    with pytest.raises(ValueError):
        validate_config(config)
