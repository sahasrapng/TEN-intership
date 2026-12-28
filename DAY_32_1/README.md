
# Job Board Platform – Level 32

## Overview
A Job Board historical sales analytics project with a Streamlit dashboard and interactive Plotly charts.

## Features
- Generates 100,000 synthetic sales records.
- Analyses historical monthly revenue.
- Compares revenue by job category and location.
- Evaluates recruitment channel performance.
- Provides interactive dashboard filters.
- Tracks execution time and peak memory.
- Validates input data and handles edge cases.

## Environment
Python 3.11

## Installation
    pip install -r requirements.txt

## Run the analysis
    python main.py --config config.json

## Launch dashboard
    streamlit run app.py

## Run tests
    python -m pytest -v

## Outputs
- data/job_sales.csv
- reports/performance.json
- reports/sales_metrics.json

## Design decisions
Pandas handles aggregation, NumPy generates reproducible synthetic records, and Plotly renders interactive charts. Streamlit provides the dashboard.

## Performance
The benchmark processes 100,000 records and records elapsed time and peak Python-tracked memory in reports/performance.json.

## Error handling
Input validation checks missing fields, duplicate IDs, invalid numeric values, and inconsistent hire counts.

## Testing and CI
Pytest runs on every push and pull request. GitHub Actions also compiles the project, runs a security audit, and executes the 100,000-record benchmark.

## Security
Dependencies are audited using pip-audit. The specified Pillow vulnerability is temporarily excluded from the audit until a fixed version is available.

## Trade-offs
Synthetic data enables repeatable testing but does not represent actual business performance. Dashboard charts aggregate the full dataset, while the detailed table displays a limited sample for responsiveness.
