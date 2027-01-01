# Event Ticket Booking Platform - Level 35

## Overview

A statistical analysis project for an Event Ticket
Booking Platform that processes 115,000 synthetic
booking records.

## Features

- Synthetic ticket booking data generation
- Scatter plot trend analysis
- Boxplot distribution analysis
- Skewness identification
- Outlier detection using IQR
- One-way ANOVA verification
- Execution-time tracking
- Automated unit testing
- GitHub Actions CI
- Dependency security auditing

## Technologies

- Python 3.11
- Pandas
- NumPy
- SciPy
- Scikit-learn
- Matplotlib
- Pytest

## Installation

pip install -r requirements.txt

## Run

python main.py

## Testing

pytest -v

## Security

pip-audit

## Dataset

115,000 synthetic event ticket booking records.

## Statistical Analysis

Scatter plots examine ticket price and booking trends.

Boxplots identify outliers and distribution patterns.

ANOVA verifies whether average booking amounts differ
significantly between event categories.

Significance level: 0.05.

## Performance

Execution time is measured using time.perf_counter()
and saved in reports/performance.json.

## Output

- data/ticket_bookings.csv
- reports/statistical_analysis.json
- reports/performance.json
- reports/plots/

## Limitations

- Data is synthetic.
- ANOVA assumes independent observations and
  appropriate residual distribution and variance conditions.
- Results should not be interpreted as real customer behaviour.
