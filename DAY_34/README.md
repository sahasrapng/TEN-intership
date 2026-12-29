
# Event Ticket Booking Platform – Level 34

## Overview
A Python-based data processing project that generates,
examines and cleans synthetic event ticket booking datasets.

## Level 34 Objectives
- Process 110,000 records.
- Introduce missing values, duplicates and outliers.
- Examine dirty datasets.
- Calculate mean, variance and standard deviation.
- Apply forward fill and backward fill.
- Compare dataset quality before and after cleaning.
- Measure execution time and memory usage.

## Technologies
- Python 3.11
- Pandas
- NumPy
- SciPy
- Scikit-learn
- Pytest
- GitHub Actions
- pip-audit

## Project Structure
- config.json: External configuration.
- src/data_generator.py: Synthetic data generation.
- src/data_cleaner.py: Data cleaning and outlier detection.
- src/statistics.py: Statistical analysis.
- src/pipeline.py: Complete processing workflow.
- main.py: Application entry point.
- tests/: Automated tests.
- reports/: Performance and statistical reports.

## Installation

    pip install -r requirements.txt

## Execution

    python main.py --config config.json

## Testing

    pytest -v

## Security Audit

    pip-audit -r requirements.txt

## Data Cleaning
1. Identify missing values.
2. Identify duplicate booking IDs.
3. Remove duplicate booking IDs.
4. Sort records by event date.
5. Apply forward fill and backward fill.
6. Fill any remaining missing numeric values
   using the median.
7. Fill remaining categorical values with Unknown.

## Statistical Analysis
Calculate:
- Mean
- Sample variance
- Sample standard deviation
- IQR-based outlier count

## Performance
The application records:
- Number of generated records.
- Number of cleaned records.
- Execution time in seconds.
- Current and peak traced memory in MB.

Actual results are stored in reports/performance.json.

## Output Files
- data/dirty_bookings.csv
- data/cleaned_bookings.csv
- reports/performance.json
- reports/statistics.json

## Automation
GitHub Actions executes the application,
automated tests and dependency security audit
on every push and pull request to main.
