# Level 29 – Job Board Platform

## Overview
A Python-based Job Board Platform that generates, validates, processes, and analyses job posting data using pandas, NumPy, SciPy, and scikit-learn.

## Features
- Generates 85,000 synthetic job records.
- Validates missing values and duplicate IDs.
- Performs salary feature engineering.
- Calculates statistical salary outliers using SciPy.
- Encodes employment categories using scikit-learn.
- Provides an interactive Streamlit dashboard.
- Supports job searches and filters.
- Displays salary, location, and employment trends.
- Measures execution time and memory usage.

## Project Structure
- `app.py` – Interactive dashboard.
- `main.py` – Main execution.
- `config.json` – External configuration.
- `src/` – Data generation, validation, and processing.
- `tests/` – Automated tests.
- `reports/` – Performance reports.
- `data/` – Generated datasets.

## Installation

Python 3.11 recommended.

```bash
python -m pip install -r requirements.txt
```

## Run the Pipeline

From inside the DAY_29 directory:

```bash
python main.py
```

## Launch Dashboard

```bash
streamlit run app.py
```

## Run Tests

```bash
python -m pytest tests/ -v
```

## Performance Benchmark

Target: 85,000 records.

The pipeline records:
- Total records processed.
- Processing time in seconds.
- Records processed per second.
- Memory usage in MB.
- Salary outlier count.

Results are saved to `reports/performance.json`.

## Design Notes
- Modular architecture separates generation, validation, and processing.
- Configuration is stored outside application code.
- Vectorized operations reduce unnecessary Python loops.
- Deterministic data generation supports reproducible tests.
- CSV files store generated and processed records.

## Security
- No credentials or API keys are required.
- Input validation prevents malformed datasets.
- Dependencies are checked using pip-audit.
- GitHub Actions runs automated tests and security checks.

## Trade-offs
- Synthetic records provide reproducible testing but do not represent actual job market conditions.
- CSV provides simple storage but is less suitable for concurrent production workloads.
- Label encoding supports numerical analysis but does not imply ranking between job categories.
- Salary outliers are statistical indicators, not necessarily incorrect salaries.

## Performance Results
Actual processing time and memory usage are recorded after execution. No benchmark result is assumed in advance.

## Level 29 Objective
Successfully process 85,000 job records while maintaining validation, automated testing, security checks, and performance monitoring.
