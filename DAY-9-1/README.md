
# Hospital Appointment Booking – Web Scraper

## Project Overview
This project uses Python and BeautifulSoup to extract structured tables from publicly accessible hospital webpages.

The extracted information can include:
- Doctor directories
- Hospital departments
- Publicly displayed availability
- Appointment-related information

## Technologies Used
- Python
- BeautifulSoup
- Requests
- Pandas
- HTML
- Pytest

## Project Features
1. Extracts structural HTML tables.
2. Validates input URLs.
3. Handles request failures and timeouts.
4. Retries failed webpage requests.
5. Converts extracted tables into Pandas DataFrames.
6. Handles missing tables and empty HTML.
7. Uses external configuration through config.json.
8. Includes automated unit and edge-case tests.
9. Measures execution time using time.perf_counter().

## Project Structure
```text
DAY-9-1/
├── scraper.py
├── config.json
├── requirements.txt
├── benchmark.py
├── README.md
├── tests/
│   ├── test_scraper.py
│   └── sample.html
```

## Installation

Install dependencies:

```bash
pip install -r requirements.txt
```

## Running the Tests

```bash
PYTHONPATH=. pytest tests/ -v
```

## Performance Measurement

Run:

```bash
python benchmark.py
```

The benchmark executes table extraction 1000 times.

Actual execution-time measurements will be recorded here after running the benchmark.

## Error Handling
- Invalid URLs
- Empty URLs
- Request timeouts
- Failed HTTP requests
- Missing HTML tables
- Empty HTML content

## Automated Testing
GitHub Actions automatically runs the tests on pushes and pull requests to the main branch.

## Design Notes
- Web scraping and table extraction are separated into functions.
- Configuration values are stored outside the Python source code.
- Sample HTML is used for repeatable testing.
- Public webpages only should be scraped.
- No private patient information is collected.

## Project Status
Day 9 – Level 9 implementation in progress.
