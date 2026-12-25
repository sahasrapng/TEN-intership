# Job Board Platform - Level 30

## Overview
A data cleaning and analysis pipeline for job listing datasets.
Processes 90,000 records and evaluates data quality,
numerical variation and missing-value handling.

## Features
- Generate 90,000 dirty job records.
- Detect missing values and duplicate records.
- Identify invalid salary and experience values.
- Standardize inconsistent text.
- Calculate numerical standard deviations.
- Apply forward fill and backward fill.
- Compare before-and-after data quality.
- Track execution time and memory usage.
- Automated testing with pytest.
- GitHub Actions CI and dependency security auditing.

## Installation

    python -m pip install -r requirements.txt

## Run

    python main.py

## Run tests

    python -m pytest tests/ -v

## Configuration

Modify config.json to change:
- Record count
- Random seed
- Missing-value ratio
- Duplicate ratio
- Output paths
- Fill columns

## Output

- data/dirty_jobs.csv
- data/processed_jobs.csv
- data/performance.json

## Design Notes

The project separates data generation, cleaning,
inspection and pipeline execution.

Forward fill handles missing values using the previous
available observation. Backward fill handles remaining
leading missing values using the next available observation.

Standard deviation measures the spread of numerical
job attributes.

## Performance

The pipeline records:
- Requested and processed records
- Execution time
- Peak traced Python memory

Actual measurements are written to performance.json.

## Security

- No credentials or API keys are required.
- Configuration is separated from application code.
- Input validation is performed.
- Dependencies are audited in CI.
- File paths are configurable.

## Trade-offs

Forward/backward filling is convenient for demonstrating
missing-data strategies, but may transfer values between
unrelated job listings. Production datasets should use
domain-specific or grouped imputation where appropriate.

Standard deviation is calculated using pandas sample
standard deviation. Missing numerical values are excluded.

The memory measurement uses Python tracemalloc and is
not a measurement of total operating-system memory.

## Testing

Tests cover generation, missing values, duplicate
detection, standard deviation, filling, invalid data,
and edge cases.

GitHub Actions executes tests on every push and pull request.
