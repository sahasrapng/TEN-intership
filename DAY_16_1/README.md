# E-commerce Product Catalogue – Level 16

## Interactive Historical Sales Dashboard

## Overview

This project builds an interactive Streamlit dashboard for
historical e-commerce sales analysis.

It processes 20,000 synthetic transaction records and displays
sales trends, revenue distribution, category performance,
regional performance, and top-selling products.

## Features

- Processes 20,000 sales records.
- Interactive Plotly charts.
- Historical monthly revenue trends.
- Category and regional sales analysis.
- Top 10 product analysis.
- Date, category, and region filters.
- CSV upload and validation.
- Filtered CSV download.
- Performance timing report.
- Automated tests through GitHub Actions.

## Technologies

- Python
- Pandas
- NumPy
- Streamlit
- Plotly
- Pytest
- GitHub Actions

## Project Structure

See the DAY_16_1 project directory.

## Installation

Install dependencies:

pip install -r requirements.txt

## Run the dashboard

streamlit run app.py

## Generate the dataset separately

python run.py

## Run automated tests

python -m pytest tests/ -v

## Deployment

1. Push the project to GitHub.
2. Sign in to Streamlit Community Cloud.
3. Select Create app.
4. Select the repository and branch.
5. Set the main file path to DAY_16_1/app.py.
6. Select Deploy.

The deployed dashboard generates sample data automatically
when no CSV is uploaded.

## Performance

The project generates and validates 20,000 records.
Generation, validation, summary, and total execution times
are saved in reports/performance_report.json.

Actual runtime depends on the execution environment.

## Output Files

- data/historical_sales.csv
- data/monthly_sales_summary.csv
- reports/performance_report.json

## Security

- No API keys or credentials are embedded.
- Configuration is stored separately.
- Uploaded files are restricted to CSV.
- Upload size is limited to 10 MB.
- Required columns and numeric values are validated.
- Invalid revenue calculations are rejected.
- Output paths are checked for path traversal.

## Limitations

- Synthetic data does not represent actual business performance.
- The sample dataset is regenerated from a fixed random seed.
- CSV upload is limited to 10 MB.
- Historical trends do not establish future sales performance.
- Dashboard performance depends on the hosting environment.

## Future Improvements

- Connect a database for live sales data.
- Add monthly and yearly comparisons.
- Add customer segmentation.
- Add sales forecasting.
- Add product-level profitability analysis.
- Introduce role-based access for business users.
