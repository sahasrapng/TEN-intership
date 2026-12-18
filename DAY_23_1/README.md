
# Student Attendance Portal - Level 23.1

## Overview

This project implements feature engineering and machine learning
for a Student Attendance Portal.

It processes 55,000 synthetic attendance records and engineers
helper variables to improve the prediction of future attendance.

## Dataset

- Students: 550
- Attendance days: 100
- Total records: 55,000
- Historical observation period: 80 days
- Prediction period: 20 days
- Departments: CSE, ECE, EEE, MECH, CIVIL

## Features

1. Synthetic attendance data generation.
2. Input validation and error handling.
3. Attendance ratio calculations.
4. Present, absent, late and leave components.
5. Weekday and weekend attendance features.
6. Monthly attendance components.
7. Historical attendance trends.
8. Attendance consistency and variability.
9. Consecutive absence streak detection.
10. Random Forest regression.
11. Baseline versus engineered-feature comparison.
12. R-squared, MAE and RMSE evaluation.
13. Feature importance reporting.
14. Execution-time measurement.

## Feature Engineering

The application generates:

- Present ratio
- Absent ratio
- Late ratio
- Leave ratio
- Attendance rate
- Weekday attendance rate
- Weekend attendance rate
- First-half attendance
- Recent-half attendance
- Attendance trend
- Attendance consistency
- Monthly attendance mean
- Monthly attendance standard deviation
- Maximum absence streak

## Prediction Method

The first 80 attendance days are used to engineer
predictor variables.

The final 20 days are used as the prediction target.

The target is future attendance percentage.

## Machine Learning

Algorithm: Random Forest Regressor.

Two models are compared:

1. Baseline model using historical attendance rate.
2. Engineered model using all engineered features.

Evaluation metrics:

- R-squared
- Mean Absolute Error
- Root Mean Squared Error

## Installation

    pip install -r requirements.txt

## Execute

    python main.py

## Run Tests

    python -m pytest tests/ -v

## Output Files

### Data

- data/raw/attendance.csv
- data/processed/student_features.csv

### Reports

- reports/performance.json
- reports/model_comparison.json
- reports/feature_importance.csv
- reports/attendance_model.joblib

## Performance

The application records execution time and
records processed per second.

The performance report is generated automatically.

## Testing

Automated tests cover:

- Record generation
- Reproducibility
- Missing values
- Invalid columns
- Duplicate records
- Invalid student IDs
- Attendance ratios
- Feature calculations
- Absence streak calculations
- Prediction target validation
- Model training
- Model evaluation
- Model artifact creation

## Security

- No hardcoded credentials.
- No dynamic code execution.
- Input validation.
- Configuration separated from source code.
- Local synthetic data generation.
- Automated source security checks.

## Design Notes

The application follows modular architecture.

Data generation, feature engineering and model training
are separated into individual modules.

The model uses historical attendance only to predict
future attendance, avoiding target leakage.

## Trade-offs

- Synthetic data may not represent real attendance behavior.
- Random Forest is less interpretable than a simple linear model.
- A small student population can make R-squared unstable.
- Feature importance indicates predictive usefulness,
  not causation.
- More features do not guarantee a higher R-squared score.
- The model is designed for experimentation, not
  deployment as an actual student decision system.

## Level 23.1 Outcome

A feature-engineered attendance prediction pipeline
processing 55,000 records with baseline comparison,
model evaluation, feature importance and performance reporting.
