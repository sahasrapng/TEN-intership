# Event Ticket Booking Platform - Level 35

## Overview

A machine learning project that uses synthetic helper
variables to improve regression model R-squared.

## Dataset

115,000 synthetic event ticket booking records.

## Feature Engineering

- Discount ratios
- Service fee ratios
- Average ticket cost
- Price per ticket
- Discount per ticket
- Fee per ticket
- Booking day
- Booking month
- Booking weekday
- Booking quarter
- Weekend indicator

## Machine Learning

- Linear Regression
- Random Forest Regression

## Evaluation

- R-squared
- Mean Absolute Error
- Root Mean Squared Error

## Installation

pip install -r requirements.txt

## Run

python main.py

## Tests

pytest -v

## Security

pip-audit

## Output

- data/processed_bookings.csv
- reports/model_results.json
- reports/performance.json
- reports/ticket_model.joblib

## Performance

The pipeline records execution time for processing
and model training.

## Limitations

Synthetic data does not guarantee real-world
predictive performance.
