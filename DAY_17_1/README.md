# Food Delivery Tracker – DAY_17_1

## Project Overview

A Python-based web scraping and data analysis project that
uses BeautifulSoup to extract structural tables from public
web portals.

The application converts HTML tables into pandas DataFrames,
cleans extracted information and performs statistical analysis.

The system is designed to handle up to 25,000 records.

## Features

- Extracts HTML tables using BeautifulSoup.
- Supports multiple tables and public portal URLs.
- Extracts table headers and rows.
- Normalizes column names.
- Handles inconsistent row lengths.
- Cleans missing and duplicate records.
- Processes up to 25,000 records.
- Calculates descriptive statistics using SciPy.
- Performs delivery segmentation using KMeans.
- Measures scraping and processing time.
- Exports processed records to CSV.
- Generates JSON performance reports.
- Includes automated pytest coverage.

## Technology Stack

- Python 3.11
- BeautifulSoup4
- Requests
- lxml
- pandas
- NumPy
- SciPy
- scikit-learn
- pytest

## Environment Setup

Create a virtual environment:

python -m venv .venv

Activate on Windows:

.venv\Scripts\activate

Activate on Linux/macOS:

source .venv/bin/activate

Install dependencies:

pip install -r requirements.txt

## Execution

Run the entire project:

python main.py

## Configuration

Update config/config.json to configure:

- Target public portal URLs
- Allowed hostnames
- Maximum record count
- Request timeout
- Maximum HTML response size
- Output file paths
- Random seed
- Cluster count

Only scrape portals that permit automated access.

## Output Files

### scraped_deliveries.csv

Contains extracted and processed table records.

### performance_report.json

Contains:

- URLs attempted
- Records extracted
- Scraping execution time
- Processing execution time
- Total execution time
- Records per second
- Numeric column statistics
- Cluster distribution
- Scraping errors

## Testing

Run all tests:

pytest tests/ -v

Run scraper tests:

pytest tests/test_scraper.py -v

Run processor tests:

pytest tests/test_processor.py -v

## Performance Benchmark

The application supports a maximum of 25,000 records.

Execution time is measured using time.perf_counter().

The benchmark includes:
- HTML table extraction
- Data cleaning
- Statistical analysis
- Clustering

The actual execution time depends on hardware,
network speed and website response time.

A 25,000-row controlled HTML fixture is used to
test extraction and processing capacity.

## Input Validation

- URL scheme validation
- Host allowlist validation
- Public IP address validation
- Missing table handling
- Missing cell handling
- Empty dataset checks
- Duplicate record removal
- Numeric data validation
- Maximum record limits

## Security Checks

- Restricts scraping to configured hosts.
- Allows HTTPS only.
- Rejects local and private IP addresses.
- Disables HTTP redirects.
- Uses request timeouts.
- Limits HTML response size.
- Does not execute scraped content.
- Does not store credentials in source code.

## Design Notes

1. scraper.py handles HTTP requests and HTML extraction.
2. data_processor.py cleans and analyzes extracted records.
3. main.py coordinates execution and output generation.
4. config.json stores external settings.
5. pytest verifies scraping and processing behavior.
6. GitHub Actions automates testing.

## Trade-offs and Limitations

- Websites may change their HTML structure.
- Public portals may limit automated requests.
- Different tables may contain incompatible columns.
- BeautifulSoup cannot directly extract JavaScript-rendered tables.
- Synthetic test fixtures do not represent actual delivery data.
- KMeans requires numeric features and a chosen cluster count.
- Large datasets may require pagination or streaming.

## Future Improvements

- Add pagination support.
- Introduce scheduled scraping.
- Integrate real food delivery datasets.
- Add database storage.
- Implement real-time delivery tracking.
- Add a dashboard.
- Improve data quality monitoring.
- Introduce retry and rate-limit handling.

## Performance Goal

Successfully extract, clean and analyze up to
25,000 HTML table records while recording
execution time and processing throughput.

## License

For educational and internship purposes.
