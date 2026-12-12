# Food Delivery Tracker – DAY 17

## Project Overview

The Food Delivery Tracker is a Python-based data processing and
analysis application designed to process 25,000 synthetic food
delivery records.

It uses pandas, NumPy, SciPy and scikit-learn for data
processing, statistical analysis and machine learning.

## Features

- Generates 25,000 synthetic food delivery records.
- Validates input data and handles invalid records.
- Calculates delivery speed and total order time.
- Identifies delayed deliveries.
- Calculates average delivery time and order value.
- Performs statistical analysis using SciPy.
- Uses KMeans clustering to segment delivery records.
- Measures processing time and throughput.
- Exports processed records to CSV.
- Generates a JSON performance report.
- Includes automated tests using pytest.

## Technology Stack

- Python 3.11
- pandas
- NumPy
- SciPy
- scikit-learn
- pytest

## Project Structure

DAY_17/
- config/
- data/
- tests/
- main.py
- data_processor.py
- requirements.txt
- README.md
- .gitignore

## Environment Setup

Create a virtual environment:

python -m venv .venv

Activate on Windows:

.venv\Scripts\activate

Activate on Linux/macOS:

source .venv/bin/activate

Install dependencies:

pip install -r requirements.txt

## Execution

Run the application:

python main.py

The application generates 25,000 records, processes them,
performs analysis and saves the outputs.

## Output Files

data/processed_deliveries.csv

Contains processed delivery records and engineered features.

data/performance_report.json

Contains:
- Total records
- Average delivery time
- Median delivery time
- Delivery time standard deviation
- Delivery time skewness
- Delayed order count
- Delay percentage
- Average order value
- Average customer rating
- Cluster distribution
- Processing time
- Records processed per second

## Testing

Run all tests:

pytest tests/ -v

Run the 25,000-record test:

pytest tests/test_tracker.py -k 25000 -v

## Performance Benchmark

The application is configured to process 25,000 records.

Execution time is measured dynamically using time.perf_counter().

The actual processing duration depends on the machine, Python
version and available system resources.

The measured result is saved in performance_report.json.

## Input Validation

The application checks:

- Missing columns
- Missing values
- Duplicate order IDs
- Invalid numerical values
- Infinite values
- Negative distances
- Invalid customer ratings
- Invalid delivery times
- Invalid cluster counts

## Design Notes

1. Data generation and analysis are separated into modules.
2. Configuration values are maintained in config.json.
3. pandas handles structured records.
4. NumPy performs numerical operations.
5. SciPy provides statistical analysis.
6. scikit-learn performs feature scaling and clustering.
7. pytest verifies application behavior.
8. CSV and JSON provide portable output formats.

## Security Checks

- No passwords or API keys are stored in source code.
- No external user input is executed as Python code.
- Configuration is loaded from a local JSON file.
- File paths are constructed relative to the project directory.
- No unnecessary network access is performed.
- Generated data is stored locally.

## Trade-offs and Limitations

- Synthetic records do not represent actual customer behavior.
- KMeans requires a predefined cluster count.
- StandardScaler is sensitive to extreme values.
- Statistical patterns may not generalize to real delivery operations.
- The current application processes data in memory.
- Delivery time estimates are simulated rather than obtained
  from live GPS or restaurant systems.

## Future Improvements

- Integrate real-time GPS tracking.
- Add restaurant and delivery partner APIs.
- Introduce predictive delivery-time models.
- Use streaming or batch processing for larger datasets.
- Add a dashboard for delivery performance.
- Improve clustering using silhouette analysis.
- Add database integration for persistent storage.

## Performance Goal

Successfully generate and process 25,000 records while
recording execution time and throughput.

## License

For educational and internship purposes.
