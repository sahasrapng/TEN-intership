# Movie Recommendation App – Level 38

## Project overview

A Python and SQLite project that demonstrates structured SQL
INNER and OUTER JOIN operations on a large movie recommendation
database.

## Level 38 objectives

- Generate 130,000 movie records.
- Generate 130,000 user records.
- Generate 1.3 million rating records.
- Generate 1.3 million watch-history records.
- Create relational SQL tables with foreign keys.
- Execute INNER JOIN queries.
- Execute LEFT OUTER JOIN queries.
- Execute RIGHT OUTER JOIN equivalents.
- Execute FULL OUTER JOIN equivalents.
- Create indexes for frequently joined columns.
- Measure data-generation and query execution time.
- Save database performance reports.

## Technologies

- Python 3.11+
- SQLite
- NumPy
- pandas
- pytest

## Installation

From the DAY_38_1 directory:

    python -m pip install -r requirements.txt

## Run the application

    python main.py

## Run tests

    python -m pytest -v

## Configuration

Edit config/settings.json to change:

- record_count
- user_count
- ratings_per_movie
- random_seed
- database_path
- report_path
- query_limit
- batch_size

## SQL operations

The project demonstrates:

1. INNER JOIN
2. LEFT OUTER JOIN
3. RIGHT OUTER JOIN equivalent
4. FULL OUTER JOIN equivalent
5. Multi-table movie and genre joins
6. User watch-history joins

SQLite supports LEFT JOIN natively. RIGHT and FULL OUTER JOIN
operations are implemented using equivalent LEFT JOIN queries
for compatibility.

## Generated outputs

- data/movie_recommendation.db
- reports/performance.json

The JSON report contains table record counts, query result counts,
database integrity status, and execution timings.

## Performance measurement

The pipeline uses time.perf_counter() to measure data generation,
SQL query execution, and total execution time.

Actual performance depends on the GitHub Actions runner.

## Security

- SQL values use parameterized queries.
- Database relationships use foreign keys.
- Table names used in dynamic SQL come from a fixed allowlist.
- Dependencies are audited using pip-audit.

## Limitations

The generated data is synthetic and intended for testing SQL
query performance. Query result samples are limited by the
configured query_limit to avoid excessive memory usage.
