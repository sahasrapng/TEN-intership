# Food Delivery Tracker - Level 18

## Overview

A Python-based data cleaning and analysis project
for food delivery records.

The project examines dirty datasets, calculates
standard deviation, detects outliers, and handles
missing values using forward fill and backward fill.

## Features

- Generates 30,000 synthetic delivery records.
- Identifies missing values.
- Calculates mean and standard deviation.
- Detects unusual values using the 3-sigma rule.
- Handles invalid numeric values.
- Implements forward fill.
- Implements backward fill.
- Generates cleaned CSV output.
- Produces a data quality report.
- Includes automated unit tests.
- Measures execution time and throughput.

## Project Structure

DAY_18/
- data/
- output/
- tests/
- config.py
- data_cleaner.py
- generate_data.py
- main.py
- requirements.txt
- README.md

## Installation

pip install -r requirements.txt

## Run

python generate_data.py

python main.py

## Testing

PYTHONPATH=. pytest tests/ -v

## Dataset

The synthetic dataset contains 30,000 records
with missing values, invalid entries and outliers.

## Missing Value Strategies

Forward Fill:
Uses the previous available value.

Backward Fill:
Uses the next available value.

Both:
Applies forward fill followed by backward fill.

## Statistical Analysis

Calculates mean and standard deviation
for numerical delivery attributes.

Uses a three-standard-deviation threshold
to identify potential outliers.

## Performance

Target dataset: 30,000 records.

Actual execution time and throughput are printed
during execution and should be recorded after testing.

## Security

- No hardcoded credentials.
- No external data execution.
- Input schema validation.
- Invalid values handled safely.
- Configuration separated from processing logic.

## Limitations

- Forward and backward fill may propagate
  inaccurate values.
- Standard deviation is sensitive to extreme values.
- Synthetic data may not represent actual
  delivery operations.
- Filling an entire missing column requires
  a separate fallback strategy.

## Future Improvements

- Use median and KNN imputation.
- Add interactive data visualizations.
- Process larger datasets in chunks.
- Add real-time delivery data integration.
- Compare multiple imputation strategies.

## License

Educational project.
