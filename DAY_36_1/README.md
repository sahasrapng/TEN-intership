# Event Ticket Booking – Historical Sales Dashboard

## Level 36

### Objective
Build an interactive Streamlit dashboard to analyze historical
event ticket sales using 1,20,000 booking records.

## Features

- Synthetic sales data generation.
- Historical monthly revenue analysis.
- Daily sales trends.
- Event category comparisons.
- Ticket type distribution.
- Payment method analysis.
- Interactive date filters.
- Interactive category filters.
- Filtered CSV download.
- Performance measurement.
- Automated tests.
- Security auditing.

## Installation

    pip install -r requirements.txt

## Generate dataset

    python main.py

## Launch dashboard

    streamlit run app.py

## Run tests

    pytest -v

## Dataset

The project generates 1,20,000 booking records with:
- Booking date
- Event category
- Ticket type
- Quantity
- Unit price
- Discount percentage
- Revenue
- Payment method

## Outputs

- data/ticket_sales.csv
- reports/performance.json

## Dashboard charts

1. Monthly revenue trends.
2. Category-wise revenue.
3. Ticket type distribution.
4. Daily revenue analysis.
5. Payment method analysis.

## Performance

Execution time is measured for:
- Dataset generation.
- Input validation.
- Complete data pipeline.

Actual execution times are saved in reports/performance.json.
