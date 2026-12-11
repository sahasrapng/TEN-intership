# E-commerce Product Catalogue – Level 15

## Overview
This project applies synthetic feature engineering to an
E-commerce Product Catalogue containing 15,000 records.

It creates ratio-based, date-based, and interaction features
to improve regression model performance.

## Features
- Generates 15,000 synthetic product records.
- Creates discount and stock availability ratios.
- Extracts date-based variables.
- Creates price and seasonal components.
- Compares baseline and engineered regression models.
- Measures R-squared and Mean Absolute Error.
- Records execution time.
- Saves processed data and model reports.

## Technologies
- Python
- Pandas
- NumPy
- Scikit-learn
- Pytest
- GitHub Actions

## Project Structure
See the project folder structure.

## Run the project

Install dependencies:

pip install -r requirements.txt

Run:

python run.py

Run tests:

python -m pytest tests/ -v
## Outputs
- data/products_engineered.csv
- reports/model_report.json

GitHub Actions also uploads these outputs as an artifact.

## Model Evaluation
The baseline and engineered models are compared using
R-squared and Mean Absolute Error on the same test split.

A positive R-squared difference indicates improvement
on that particular test split.

## Security
- No embedded credentials or secrets.
- Configuration is stored separately.
- Input validation is performed.
- Output paths are checked for unsafe traversal.

## Limitations
- The dataset is synthetic.
- Results may not generalize to real customer behavior.
- Linear regression may not capture every nonlinear relationship.
- Feature engineering does not guarantee improved R-squared.
