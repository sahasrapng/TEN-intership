
# Event Ticket Booking Platform – Level 33

## Overview
A data science project that generates and analyses synthetic event ticket booking records. It predicts booking completion using Logistic Regression and evaluates booking patterns using statistical analysis.

## Record Capacity
- Target dataset: 105,000 records
- Maximum configured capacity: 500,000 records
- Reproducible synthetic data using a configurable random seed.

## Environment
- Python 3.11
- pandas
- NumPy
- SciPy
- scikit-learn
- pytest
- joblib

## Installation
    python -m pip install -r requirements.txt

## Run
    python main.py --config config.json

## Tests
    python -m pytest -v

## Features
1. Synthetic ticket booking generation.
2. Input validation and duplicate detection.
3. Statistical analysis using SciPy z-scores.
4. Booking completion prediction using Logistic Regression.
5. Categorical encoding and numerical scaling.
6. Accuracy, precision, recall, F1 and ROC-AUC evaluation.
7. Execution time and memory tracking.
8. Model and report persistence.

## Output Files
- data/event_bookings.csv
- reports/booking_model.joblib
- reports/model_metrics.json
- reports/performance.json
- reports/statistical_analysis.json

## Design Decisions
- Configuration is separated from application code.
- A fixed random seed supports reproducibility.
- A scikit-learn pipeline keeps preprocessing and training together.
- Stratified train-test splitting preserves target class proportions.
- SciPy z-scores identify unusually large or small numerical values.

## Error Handling
- Rejects invalid record counts and configuration values.
- Checks required columns, numeric values and booking IDs.
- Rejects invalid prices, discounts, ages and booking statuses.
- Stops model training when there are insufficient records or only one target class.

## Testing and CI
Pytest checks data generation, validation, edge cases, statistical analysis and model training. GitHub Actions runs tests on pushes and pull requests.

## Security
Dependencies are checked with pip-audit. No credentials or personal customer information are required because the data is synthetic.

## Trade-offs and Limitations
- Synthetic data does not represent real customer behaviour.
- Logistic Regression is selected for interpretability and speed.
- Z-score analysis can be affected by skewed distributions.
- Model accuracy depends on the generated target distribution.
- Execution time varies with hardware and dependency versions.

## Performance
The pipeline records total execution time and peak memory usage for the configured 105,000 records in reports/performance.json.
