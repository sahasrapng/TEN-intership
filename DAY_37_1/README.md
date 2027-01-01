# Movie Recommendation App – Level 37

## Overview

A Python-based Movie Recommendation App that generates movie records,
builds a content-based recommendation model, and extracts structural
tables from public web portals using BeautifulSoup.

## Features

- Handles 125,000 movie records.
- Generates reproducible synthetic movie data.
- Extracts HTML tables using BeautifulSoup.
- Saves extracted tables as CSV files.
- Uses TF-IDF and nearest-neighbour similarity for recommendations.
- Validates configuration and input data.
- Records generation, training, recommendation, scraping, and total runtime.
- Includes automated tests and GitHub Actions CI.
- Includes a dependency security audit.

## Environment

Python 3.11

Install dependencies:

    pip install -r requirements.txt

## Run the complete pipeline

From the repository root:

    cd DAY_37
    python -m pip install -r requirements.txt
    python main.py

## Enable public table scraping

Open config.json and change:

    "scrape_enabled": true

Set scrape_url to the public page you are permitted to access.
The scraper extracts structural HTML tables and saves them under
data/scraped_tables/.

Respect the website's terms, robots.txt guidance, rate limits, and
applicable copyright restrictions. Do not scrape private or restricted
content.

## Output files

- data/movies.csv
- data/scraped_tables/
- reports/performance.json

## Recommendation method

Movie genres and overviews are converted into TF-IDF vectors.
NearestNeighbors with cosine distance identifies similar movies.

## Testing

    pytest -v

Tests cover configuration validation, data generation, HTML table
extraction, recommendation behaviour, and invalid inputs.

## Performance

The pipeline processes 125,000 generated movie records.
Actual timings are recorded in reports/performance.json when main.py runs.
Runtime depends on the machine and available resources.

## Security

Run:

    pip-audit

## CI

GitHub Actions runs tests, generates the dataset, verifies output files,
and audits dependencies on pushes and pull requests to main.
