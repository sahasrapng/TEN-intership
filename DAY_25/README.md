
# Personal Finance Tracker – Level 25

## Project Overview

A Python-based Personal Finance Tracker that analyses income, expenses, savings and unusual financial transactions.

The application uses Pandas, NumPy, SciPy and Scikit-learn to process 65,000 financial records.

## Features

- Income and expense tracking.
- Monthly financial summaries.
- Category-wise expense analysis.
- Savings rate calculation.
- Interactive Streamlit dashboard.
- Transaction filtering and CSV export.
- Unusual transaction detection.
- Performance benchmarking.
- Automated unit and edge-case testing.

## Technology Stack

- Python 3.11
- Pandas
- NumPy
- SciPy
- Scikit-learn
- Streamlit
- Plotly
- Pytest
- GitHub Actions

## Project Structure

Personal_Finance_Tracker/
- app.py
- main.py
- config.json
- requirements.txt
- README.md
- src/
- tests/
- data/
- reports/
- .github/workflows/ci.yml

## Environment Setup

Create a virtual environment:

    python -m venv .venv

Windows activation:

    .venv\Scripts\activate

Install dependencies:

    python -m pip install -r requirements.txt

## Run the Project

Generate 65,000 records and run the benchmark:

    python main.py

Launch the interactive dashboard:

    streamlit run app.py

## Run Tests

    python -m pytest tests/ -v

## Performance Benchmark

The project processes 65,000 synthetic transactions.

The benchmark measures:

1. Data validation time.
2. Financial analytics time.
3. Anomaly detection time.
4. Total execution time.

The benchmark report is saved to:

    reports/performance.json

Actual execution time depends on the system hardware and software environment.

## Data Validation

The application checks:

- Missing columns.
- Invalid dates.
- Invalid transaction types.
- Negative and zero amounts.
- Infinite and missing values.
- Duplicate transaction IDs.
- Empty descriptions and categories.

Invalid data raises clear errors instead of silently changing financial totals.

## Configuration

All major settings are maintained in config.json.

Default record count: 65,000

Random seed: 42

Anomaly contamination: 0.02

Currency: INR (₹)

## Testing and CI

GitHub Actions automatically:

1. Installs Python dependencies.
2. Verifies the required libraries.
3. Executes pytest.
4. Audits dependencies for known vulnerabilities.

Triggers: Push, Pull Request and Manual Workflow Dispatch.

## Security Review

- No passwords or banking credentials are stored.
- Real transaction CSV files are excluded from Git.
- Uploaded data is validated before analysis.
- Upload size is limited by configuration.
- No uploaded code is executed.
- GitHub Actions uses read-only repository permissions.
- pip-audit checks dependencies.

## Design Notes

- Modular architecture separates generation, processing and presentation.
- Vectorised Pandas and NumPy operations improve processing efficiency.
- SciPy calculates statistical Z-scores.
- Isolation Forest identifies unusual transaction patterns.
- Streamlit provides interactive visualisation.
- JSON configuration keeps settings outside application code.

## Trade-offs Report

| Design | Advantage | Limitation |
|---|---|---|
| CSV storage | Simple and portable | Not suitable for heavy concurrent access |
| Synthetic data | Reproducible testing | Not real personal spending |
| Isolation Forest | Identifies unusual patterns | Can flag legitimate purchases |
| Streamlit | Fast dashboard development | Limited frontend customisation |
| Fail-fast validation | Protects calculation accuracy | Invalid rows require correction |

## Level 25 Completion Checklist

- [x] Pandas environment
- [x] NumPy environment
- [x] SciPy environment
- [x] Scikit-learn environment
- [x] 65,000-record dataset support
- [x] README documentation
- [x] Input validation
- [x] Unit tests
- [x] Edge-case tests
- [x] External configuration
- [x] Error handling
- [x] GitHub Actions CI
- [x] Performance measurement
- [x] One-command benchmark and dashboard launch
- [x] Security review
- [x] Design notes
- [x] Trade-offs report
