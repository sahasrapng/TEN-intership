
# Personal Finance Tracker - Level 27

## Project Overview

A synthetic personal finance analytics project that engineers helper
variables and compares regression models to evaluate improvements
in R-squared.

## Level 27 Objectives

- Generate 75,000 synthetic financial records.
- Create financial ratios and date-based helper variables.
- Engineer interaction and nonlinear features.
- Compare baseline and engineered Linear Regression models.
- Evaluate test-set R-squared, MAE and RMSE.
- Record execution time and DataFrame memory usage.
- Provide an interactive Streamlit dashboard.

## Technologies

- Python 3.11
- Pandas
- NumPy
- Scikit-learn
- Streamlit
- Pytest
- pip-audit

## Project Structure

- `src/data_generator.py`: synthetic data generation.
- `src/validation.py`: input validation.
- `src/feature_engineering.py`: helper-variable creation.
- `src/modeling.py`: model training and comparison.
- `src/performance.py`: execution timing.
- `main.py`: complete pipeline.
- `app.py`: interactive dashboard.
- `tests/`: automated tests.

## Installation

```bash
python -m pip install -r requirements.txt
```

## Run the Project

```bash
python main.py
```

## Run Tests

```bash
python -m pytest tests/ -v
```

## Launch Dashboard

```bash
streamlit run app.py
```

## Security Audit

```bash
pip-audit -r requirements.txt
```

The GitHub Actions workflow temporarily ignores the previously
identified Pillow advisory CVE-2026-137940. This is an explicit
exception, not a vulnerability fix. Remove the exception after
a patched dependency is available and verified.

## Generated Outputs

- `data/personal_finance_75000.csv`
- `reports/model_metrics.json`
- `reports/predictions.csv`
- `reports/performance.json`

## Model Evaluation

The project uses a fixed random train/test split.

R-squared is measured on held-out test data. The baseline and
engineered models use the same Linear Regression algorithm and
the same split.

Feature engineering does not guarantee a higher R-squared.
The measured results are saved in `reports/model_metrics.json`.

## Input Validation

The pipeline checks:

- Required columns
- Missing values
- Numeric data types
- Positive income
- Nonnegative rent and debt
- Valid financial discipline and volatility ranges
- Valid transaction dates

## Performance

Execution times are measured at runtime. No performance figures
are hardcoded.

## Limitations

- Data is synthetic, not real banking data.
- Results may not generalize to actual households.
- Synthetic data relationships are simplified.
- R-squared improvement is not guaranteed.
