# Level 29_1 – Job Board Web Scraper

## Overview
A Python web scraping project that extracts structured tables from publicly accessible web portals using BeautifulSoup.

## Features
- Extracts HTML tables using BeautifulSoup.
- Identifies table headers and rows.
- Supports multiple public portal URLs.
- Cleans and standardizes scraped data.
- Removes duplicate records.
- Handles invalid HTML, request failures and missing values.
- Supports processing up to 85,000 records.
- Measures processing time and memory consumption.
- Generates CSV datasets and JSON performance reports.

## Technologies
- Python 3.11
- BeautifulSoup
- Requests
- Pandas
- NumPy
- SciPy
- Scikit-learn
- Pytest

## Installation

```bash
python -m pip install -r requirements.txt
```

## Configuration

Add permitted public portal URLs to `config.json`.

Check each portal's terms of service and robots.txt before scraping.

## Run

```bash
python main.py
```

## Testing

```bash
python -m pytest tests/ -v
```

## Performance Benchmark

Target capacity: 85,000 records.

Performance report includes:
- Records processed
- Processing time
- Records per second
- Memory usage

Results are saved in `reports/performance.json`.

## Security
- URL validation.
- Request timeouts.
- No authentication bypass.
- No hardcoded credentials.
- Dependency vulnerability auditing.
- Restricted to publicly accessible pages permitted for automated access.

## Design Notes
- Modular scraping, cleaning and processing.
- Configurable target URLs and request delays.
- Reusable BeautifulSoup extraction routines.
- Automated edge-case testing.

## Trade-offs
- HTML structures differ between portals.
- JavaScript-rendered tables are not extracted by this static HTML scraper.
- CSV is simple but not ideal for large concurrent workloads.
- Network speed and portal restrictions affect scraping time.
- Synthetic 85,000-record tests validate processing capacity but do not represent actual scraped data.

## Completion Goal
Extract, clean and process up to 85,000 public job records with measurable performance and automated quality checks.
