# Personal Finance Tracker – Level 26

## Project Overview

A Python-based Personal Finance Tracker that examines dirty financial
datasets, evaluates standard deviation, and applies forward-fill and
backward-fill strategies.

The project processes a 70,000-record workload and records processing
time and throughput.

## Features

- Synthetic financial transaction generation.
- Dirty dataset examination.
- Missing-value detection.
- Duplicate transaction detection.
- Invalid amount detection.
- Category normalization.
- Standard deviation analysis using pandas and NumPy.
- Statistical outlier identification using SciPy.
- Account-wise forward fill and backward fill.
- Cleaning performance measurement.
- Streamlit dashboard.
- Automated testing.
- GitHub Actions CI.
- Dependency security audit.

## Folder Structure

- `src/data_generator.py`: creates synthetic dirty transactions.
- `src/data_cleaner.py`: inspection, statistics, and cleaning routines.
- `main.py`: executes the complete cleaning pipeline.
- `app.py`: interactive Streamlit dashboard.
- `config.json`: external project configuration.
- `tests/`: automated tests.
- `data/`: generated CSV files.
- `reports/`: performance reports.

## Installation

Python 3.11 is recommended.

From the repository root:

```bash
cd DAY_26_1
python -m pip install -r requirements.txt
