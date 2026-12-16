
# Food Delivery Tracker - Level 20

## Project Overview

An interactive Streamlit dashboard for analyzing
historical food delivery sales.

The application processes 40,000 transaction records
and provides interactive charts and sales insights.

## Features

- Historical daily and monthly revenue analysis.
- City-wise sales comparison.
- Category-wise revenue distribution.
- Top-selling product analysis.
- Interactive filters.
- Revenue and delivery KPIs.
- CSV upload and filtered data download.
- Performance monitoring.

## Technologies

- Python 3.11
- Streamlit
- Pandas
- NumPy
- Plotly
- Pytest

## Installation

    pip install -r requirements.txt

## Run Application

    streamlit run app.py

## Run Tests

    python -m pytest tests/ -v

## Dataset

The project generates 40,000 synthetic transactions
when no existing dataset is available.

## Output

- Interactive sales dashboard.
- Filtered sales data CSV.
- Performance measurements.

## Performance

Processing time is measured using time.perf_counter().

The dashboard displays data preparation time.

Actual timings depend on hardware and dataset size.

## Security

- File type restriction for uploads.
- Upload size validation.
- No hardcoded credentials.
- No unsafe code execution.
- Input validation before analysis.
- No unnecessary personal customer information.

## Limitations

Synthetic data may not represent real sales patterns.

Dashboard rendering time depends on browser and hardware.

## Future Improvements

- Connect a real sales database.
- Add forecasting.
- Add customer retention analysis.
- Deploy with Streamlit Community Cloud.
- Introduce automated sales alerts.
