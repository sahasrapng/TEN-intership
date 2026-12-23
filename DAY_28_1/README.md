# Personal Finance Tracker – Level 28

## Project Overview
An interactive Streamlit dashboard for analyzing historical sales transactions.
Uses Pandas, NumPy and Plotly to process and visualize 80,000 records.

## Features
- Historical sales trend analysis
- Category-wise sales charts
- Region-wise sales distribution
- Payment method analysis
- Interactive date, category and region filters
- Filtered transaction downloads
- Runtime and performance tracking
- Input validation and error handling

## Project Structure
- app.py: Streamlit dashboard
- main.py: Data processing entry point
- config.json: External configuration
- src/: Data generation, validation and pipeline
- tests/: Automated test suite
- data/: Generated transaction data
- reports/: Runtime metrics

## Installation

Python 3.11 is recommended.

    python -m pip install -r requirements.txt

## Run the Dashboard

    streamlit run app.py

The dashboard automatically generates the dataset if it does not exist.

## Run the Pipeline

    python main.py

## Run Tests

    python -m pytest tests/ -v

## Dataset
The generator creates 80,000 reproducible transactions with:
- Transaction ID
- Date
- Category
- Region
- Payment method
- Transaction amount

## Performance
The pipeline measures execution time for data generation,
validation and CSV export.

Results are stored in reports/runtime_metrics.json.

## Design Decisions
- NumPy generates reproducible synthetic data.
- Pandas handles filtering and aggregation.
- Plotly provides interactive charts.
- Streamlit provides the dashboard interface.
- Configuration is stored separately in config.json.

## Validation and Error Handling
Checks for missing columns, empty datasets, duplicate IDs,
missing values, invalid amounts and invalid dates.

## Security
- Automated dependency auditing through pip-audit.
- No hardcoded credentials.
- Generated files are excluded from Git.
- Pillow advisory CVE-2026-137940 is temporarily excluded
  from the audit because the patched release is unavailable.

## Trade-offs
- Synthetic data is used instead of real financial records.
- CSV is simple and portable but less efficient than a database
  for very large datasets.
- Plotly provides interactivity but adds dependency overhead.
- The dashboard loads transaction data into memory.

## Future Improvements
- Database integration
- Monthly budget tracking
- Expense forecasting
- User authentication
- Exportable financial reports
