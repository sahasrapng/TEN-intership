# E-commerce Product Catalogue – Web Scraper

## Overview
A Python-based web scraping project that uses BeautifulSoup to extract structured product information from permitted public web portals.

## Features
- HTML structural table extraction
- Product name and price extraction
- Multiple public URL support
- Processing limit of 5,000 records
- Robots.txt permission checking
- Request timeout and error handling
- CSV data export
- Execution time measurement
- Automated testing using Pytest

## Technologies
- Python 3.11
- BeautifulSoup
- Requests
- Pandas
- NumPy
- Pytest

## Installation
pip install -r requirements.txt

## Configuration
Add permitted public website URLs to config/settings.json.

Configure the maximum record count, request timeout, delay and output paths.

## Execution
Run the complete project using:

python run.py

## Output
- data/scraped_products.csv – Extracted product records
- reports/performance.json – Execution time and record count

## Testing
python -m pytest tests/ -v

## Performance
The scraper is configured to process up to 5,000 records. Actual execution time is measured using time.perf_counter() and stored in reports/performance.json.

Performance depends on network speed, website response time, page size and system resources.

## Design Notes
The application separates HTML parsing, HTTP requests, configuration and execution into independent modules. BeautifulSoup extracts structural HTML tables, while Pandas organizes the extracted records.

## Input Validation
- Validates website URLs.
- Checks HTML input.
- Handles missing table headers.
- Limits the number of extracted records.
- Handles HTTP errors and request timeouts.

## Security
- Uses a descriptive User-Agent.
- Checks robots.txt permissions.
- Does not bypass authentication or access restrictions.
- Does not execute extracted HTML or scripts.
- Uses request timeouts.
- Avoids hardcoded credentials.

## Trade-offs
- BeautifulSoup is flexible for structured HTML but depends on consistent table layouts.
- Requests is lightweight but cannot execute JavaScript-rendered pages.
- Manual URL configuration provides control but does not automatically discover pagination.
- Request delays reduce server load but increase total execution time.

## Limitations
- Only extracts HTML tables.
- Does not extract products rendered exclusively through JavaScript.
- Website layout changes may affect extraction.
- Some websites prohibit automated collection.
- Large numbers of remote requests can take considerable time.

## Future Improvements
- Add pagination discovery for permitted websites.
- Support structured JSON-LD product data.
- Add duplicate product detection.
- Add retry and backoff handling.
- Improve extraction of differently formatted tables.
- Add monitoring and performance optimization.

## Level
Level 13 – BeautifulSoup Web Scraping and 5,000-Record Processing.
