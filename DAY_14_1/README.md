# DAY 14_1 - E-commerce Product Catalogue SQL Joins

## Project Overview
A Python and SQLite project that uses structured SQL INNER JOIN
and OUTER JOIN queries to combine large e-commerce product,
category, and inventory tables.

## Features
- INNER JOIN queries.
- LEFT OUTER JOIN queries.
- RIGHT OUTER JOIN queries.
- FULL OUTER JOIN queries.
- Generates configurable product and inventory test data.
- Supports up to 2 million configured product records.
- Uses batch insertion for efficient data generation.
- Creates database indexes.
- Measures individual query execution times.
- Exports performance results to JSON.
- Includes automated edge-case tests.
- Runs tests through GitHub Actions.

## Technologies
- Python 3.11
- SQLite
- SQL
- Pytest

## Installation
pip install -r requirements.txt

## Run
python run.py

## Tests
python -m pytest tests/ -v

## Configuration
Edit config/settings.json to change:
- Database location
- Report location
- Product record count
- Batch size
- Random seed

## Output
- data/ecommerce.db
- reports/performance.json

## Security
- Uses parameterized SQL for inserted data.
- Does not accept user-provided SQL queries.
- Validates record counts and batch sizes.
- Checks configured file paths.
- Uses local test data without external credentials.

## Performance
The default configuration processes 10,000 products.
Individual JOIN execution times and total runtime are
measured and saved in the performance report.

The record count can be increased for larger benchmarks,
up to the configured limit of 2 million products.

## Trade-offs and Limitations
- Large databases require additional disk space.
- Query performance depends on indexes and data distribution.
- SQLite supports concurrent reads but has write-concurrency limits.
- RIGHT and FULL OUTER JOIN require SQLite 3.39 or newer.
- Synthetic test data does not represent every real-world workload.

## Future Improvements
- Add query execution plan analysis using EXPLAIN QUERY PLAN.
- Compare indexed and non-indexed query performance.
- Add database pagination.
- Test larger datasets on a dedicated database server.
- Compare SQLite with PostgreSQL.
