# Day 14 - E-commerce Product Catalogue Data Cleaning

## Project Overview
A Python-based data cleaning system that examines dirty e-commerce
product datasets, calculates standard deviation, and handles missing
values using forward fill and backward fill.

## Features
- Processes up to 10,000 records.
- Generates a sample dirty product dataset.
- Detects missing and invalid values.
- Removes duplicate records.
- Calculates standard deviation before and after cleaning.
- Applies forward fill and backward fill.
- Exports cleaned data to CSV.
- Records execution time and performance statistics.
- Includes automated pytest tests.
- Runs tests automatically through GitHub Actions.

## Technologies
- Python
- Pandas
- NumPy
- Pytest

## Installation
Install dependencies:

pip install -r requirements.txt

## Run the project

python run.py

## Run tests

python -m pytest tests/ -v

## Configuration
Edit config/settings.json to change:
- Input dataset
- Output dataset
- Performance report
- Maximum record count
- Fill strategy
- Random seed

## Output
- data/dirty_products.csv
- data/cleaned_products.csv
- reports/performance.json

## Data Cleaning Strategy
1. Validate the dataset and required columns.
2. Convert numeric fields into valid numeric values.
3. Identify missing and invalid values.
4. Calculate standard deviation before cleaning.
5. Remove duplicate rows.
6. Apply forward fill followed by backward fill.
7. Handle remaining missing values.
8. Calculate standard deviation after cleaning.
9. Export the cleaned dataset.

## Performance
The application is configured to process up to 10,000 records.
Actual execution time is measured during each run and saved
in reports/performance.json.

## Security Checks
- No passwords or API keys are stored.
- File paths are checked to prevent directory traversal.
- Input columns are validated.
- No external websites or untrusted scripts are executed.
- File access is restricted to project-relative paths.

## Trade-offs and Limitations
- Forward fill and backward fill assume nearby records are
  suitable replacements for missing values.
- Filling missing values can affect statistical results.
- Standard deviation is sensitive to outliers.
- The sample dataset is synthetic, not real customer data.
- Large datasets may require additional memory.

## Future Improvements
- Add outlier detection and treatment.
- Support larger datasets and chunk processing.
- Add visualizations of missing values.
- Compare mean, median, and model-based imputation.
- Add data quality dashboards.
