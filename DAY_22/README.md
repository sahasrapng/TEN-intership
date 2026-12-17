
# Student Attendance Portal - Level 22

## Project Overview

The Student Attendance Portal Level 22 project focuses on
cleaning and analyzing large, dirty attendance datasets.

The system processes 50,000 synthetic attendance records
using Python, Pandas and NumPy.

## Level 22 Objectives

- Generate 50,000 attendance records.
- Identify missing and invalid values.
- Detect and remove duplicate records.
- Analyze numerical data using standard deviation.
- Calculate mean and variance.
- Apply forward fill and backward fill.
- Compare statistical results before and after cleaning.
- Measure execution time and processing throughput.
- Generate automated performance reports.

## Technologies

- Python 3.11
- Pandas
- NumPy
- Pytest
- GitHub Actions

## Project Structure

DAY_22/
- data/raw/
- data/processed/
- reports/
- src/
- tests/
- config.json
- main.py
- requirements.txt

## Installation

Install Python 3.11 or later.

Install dependencies:

    pip install -r requirements.txt

## Run the Project

Execute the complete pipeline:

    python main.py

The program generates dirty data, analyzes it, cleans it,
applies filling strategies and saves the results.

## Data Cleaning Strategy

### 1. Missing Value Detection

Missing attendance percentages are identified using
Pandas null-value checks.

### 2. Invalid Value Detection

Attendance percentages outside the 0-100 range are
converted into missing values.

### 3. Duplicate Removal

Duplicate student, subject and date combinations
are removed.

### 4. Forward Fill

Missing values are replaced with the previous valid
attendance value within the same student-subject group.

### 5. Backward Fill

Remaining missing values are replaced with the next
valid value within the same group.

### 6. Fallback Strategy

Groups with no valid observations use the dataset
median. If the entire column is missing, zero is used
as a final fallback.

## Standard Deviation Analysis

The project calculates:

- Mean
- Variance
- Standard deviation
- Valid observation count
- Missing value count

Statistics are compared before and after filling.

Pandas sample standard deviation is used.

## Performance Analysis

The system records:

- Dataset generation time
- Data processing time
- Total execution time
- Records processed
- Records per second

Actual timings are stored in:

    reports/performance.json

Execution time depends on the machine and environment.

## Output Files

### Raw dataset

    data/raw/dirty_attendance.csv

### Cleaned dataset

    data/processed/clean_attendance.csv

### Performance report

    reports/performance.json

## Testing

Run:

    python -m pytest tests/ -v

Tests cover:

- 50,000-record generation
- Reproducibility
- Missing values
- Invalid percentages
- Input validation
- Standard deviation calculations
- Forward and backward filling
- Group isolation
- Duplicate removal
- Invalid dates
- Empty datasets
- Output generation
- Performance reporting

## GitHub Actions

Automated testing runs on every push and pull request
that changes files inside DAY_22.

The workflow also runs the complete pipeline and
validates the raw and cleaned datasets.

## Security Checks

- No passwords or API keys are required.
- No external websites are scraped.
- Input columns are validated.
- Numeric values are checked against valid limits.
- CSV and JSON outputs use controlled local paths.
- Synthetic data avoids exposing real student information.

## Design Notes

The cleaning process groups observations by student
and subject to prevent attendance values from being
transferred between unrelated students.

Dates are sorted before filling to preserve chronological
order.

## Trade-offs

- Forward and backward filling preserve group-specific
  patterns but may repeat historical values.
- Median fallback handles groups with no valid data.
- Duplicate removal may discard repeated submissions.
- Synthetic records provide repeatable performance tests
  but do not represent every real attendance pattern.
- Filling changes the distribution, so standard deviation
  must be interpreted carefully.

## Level 22 Completion Criteria

- 50,000 raw records generated.
- Dirty data analyzed.
- Standard deviation evaluated.
- Forward and backward fill executed.
- Missing values handled.
- Duplicate records removed.
- Cleaned dataset saved.
- Performance report generated.
- Automated tests executed.
- GitHub Actions configured.
