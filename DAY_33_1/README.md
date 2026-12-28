
# Event Ticket Booking – Level 33

## Overview
A Python-based Event Ticket Booking data pipeline that extracts structural tables from public web portals using BeautifulSoup and generates a 105,000-record booking dataset for benchmarking.

## Features
- BeautifulSoup HTML table extraction.
- Configurable public portal URLs.
- Synthetic booking data generation.
- Data validation and error handling.
- CSV export.
- Statistical revenue analysis using SciPy.
- Execution time and memory tracking.
- Automated tests with pytest.
- GitHub Actions CI and security auditing.

## Environment
Python 3.11

## Installation
    pip install -r requirements.txt

## Run
    python main.py --config config.json

## Run tests
    python -m pytest -v

## Outputs
- data/event_ticket_bookings.csv
- data/scraped_event_tables.csv
- reports/performance.json
- reports/data_metrics.json

## Design decisions
BeautifulSoup extracts structural HTML tables. Pandas manages tabular data, NumPy generates reproducible synthetic bookings, and SciPy calculates revenue statistics.

## Performance
The pipeline processes 105,000 booking records and records execution time and peak Python-tracked memory.

## Validation and error handling
Checks missing columns, duplicate IDs, invalid numerical values, invalid URLs, failed HTTP requests, and configuration errors.

## Security
Uses configurable request timeouts and a descriptive user agent. Dependencies are audited with pip-audit. Only scrape portals that permit automated access and respect their terms and rate limits.

## Testing and CI
Pytest runs on every push and pull request. GitHub Actions also compiles Python files, performs a security audit, and executes the 105,000-record benchmark.

## Trade-offs
Public portals may use JavaScript instead of HTML tables, restrict scraping, or change their page structure. Synthetic records ensure a repeatable benchmark but must not be mistaken for actual scraped bookings.
