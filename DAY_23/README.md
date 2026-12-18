
# Student Attendance Portal - Level 23

## Overview

Level 23 extends the Student Attendance Portal with statistical
analysis and visualization using Python.

The application processes 55,000 synthetic attendance records
and performs scatter trend analysis, boxplot visualization,
skewness identification, outlier detection and ANOVA testing.

## Dataset

- Students: 550
- Attendance days: 100
- Total records: 55,000
- Departments: CSE, ECE, EEE, MECH, CIVIL
- Attendance statuses: Present, Absent, Late, Leave

Present and Late count as attended days.
Leave is excluded from the attendance denominator.

## Features

1. Synthetic attendance data generation.
2. Input validation and duplicate detection.
3. Student-wise attendance percentage calculation.
4. Daily scatter trend visualization.
5. Department-wise attendance boxplots.
6. Statistical skewness analysis.
7. IQR-based outlier identification.
8. One-way ANOVA verification.
9. Execution-time and throughput measurement.
10. Automated tests through GitHub Actions.

## Technology Stack

- Python 3.11
- Pandas
- NumPy
- Matplotlib
- Seaborn
- SciPy
- Pytest
- GitHub Actions

## Project Structure

- data/raw: Generated attendance dataset.
- data/processed: Validated attendance records.
- reports: Statistical and performance reports.
- reports/plots: Generated visualizations.
- src: Application modules.
- tests: Automated test cases.
- config: External configuration.

## Installation

Install Python 3.11 or later.

Install dependencies:

    pip install -r requirements.txt

## Run the application

From the DAY_23 directory:

    python main.py

## Run tests

    python -m pytest tests/ -v

## Generated Outputs

### Data

- data/raw/attendance.csv
- data/processed/attendance.csv

### Reports

- reports/attendance_summary.csv
- reports/statistical_analysis.json
- reports/performance.json

### Visualizations

- reports/plots/scatter_trends.png
- reports/plots/attendance_boxplot.png

## Statistical Methods

### Scatter Analysis

Examines daily attendance trends and calculates
linear regression statistics.

### Boxplots

Compares department attendance distributions and
helps identify outliers.

### Skewness

Measures distribution asymmetry using SciPy.

### IQR

Identifies potential outliers using the 1.5 × IQR rule.

### ANOVA

One-way ANOVA tests whether the mean attendance
percentage differs across departments.

Significance level: 0.05.

Null hypothesis: All department means are equal.

A significant result indicates evidence that at least
one department mean differs. It does not identify
which departments differ.

## Performance Monitoring

Execution time and records per second are calculated
automatically and saved in reports/performance.json.

The pipeline validates the expected 55,000 records.

## Testing

Tests cover:

- Record generation.
- Reproducibility.
- Missing columns and values.
- Invalid attendance statuses.
- Duplicate records.
- Invalid student IDs.
- Attendance calculations.
- Skewness calculations.
- ANOVA calculations.
- Visualization and report generation.
- Invalid configuration.
- Empty datasets.

## Security

- No hardcoded credentials.
- No external API calls.
- No dynamic code execution.
- Input validation before analysis.
- Local synthetic data generation.
- Basic source-code security checks in CI.

## Design Notes

The application uses modular architecture to separate
data generation, validation, processing and analysis.

External JSON configuration keeps settings separate
from application logic.

Matplotlib uses a non-interactive backend for
automated environments.

## Trade-offs

- Synthetic data is reproducible but does not represent
  actual student behavior.
- ANOVA detects overall group differences but does not
  identify individual department pairs.
- Boxplot outliers are statistical flags, not necessarily
  erroneous records.
- Linear regression summarizes trends but cannot establish
  causation.
- The pipeline prioritizes simplicity and reproducibility
  over distributed processing.

## Level 23 Outcome

A complete attendance analysis pipeline capable of
processing 55,000 records, generating statistical
visualizations and producing ANOVA verification reports.
