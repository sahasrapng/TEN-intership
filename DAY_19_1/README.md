# Food Delivery Tracker – Level 19_1

## Overview

A Python-based Food Delivery Tracker that uses synthetic
feature engineering to improve delivery-time prediction.

The project processes 35,000 records and compares baseline
and engineered regression models using R-squared and MAE.

## Features

- Generates 35,000 synthetic delivery records.
- Creates ratio-based helper variables.
- Extracts date and calendar components.
- Creates nonlinear and interaction features.
- Trains baseline and engineered Linear Regression models.
- Compares R-squared and Mean Absolute Error.
- Measures execution time.
- Includes input validation and automated tests.
- Runs tests automatically through GitHub Actions.

## Feature Engineering

### Ratio features
- Value per item.
- Distance per item.

### Nonlinear features
- Squared delivery distance.

### Interaction features
- Preparation time multiplied by traffic.
- Weather multiplied by traffic.
- Distance multiplied by traffic.

### Date features
- Month.
- Day.
- Weekday.
- Weekend indicator.

## Model Evaluation

The baseline model uses original variables.

The engineered model uses original variables and
additional helper variables.

Both models use the same train/test split.

Metrics:
- R-squared.
- Mean Absolute Error.

## Installation

    pip install -r requirements.txt

## Run

    python main.py

## Run Tests

    pytest tests/ -v

## Performance

Default dataset size: 35,000 records.

The application measures:
- Data generation time.
- Feature engineering time.
- Model training and evaluation time.

Actual timings depend on hardware and execution environment.
See output/model_report.txt after running the application.

## Security

- No credentials or secrets are stored in code.
- Configuration is maintained separately.
- Input columns and values are validated.
- No dynamic code execution is used.
- Output is written to project-controlled folders.

## Design Notes

Data generation, feature engineering, model training and
application execution are separated into modules.

The same train/test split is used for both models to
support a fair comparison.

## Trade-offs and Limitations

- Synthetic data may not represent real delivery behaviour.
- Engineered variables are designed around the synthetic
  target-generation formula.
- More features can increase complexity and overfitting risk.
- R-squared improvement on synthetic data does not guarantee
  improvement on real-world data.
- Date components may not generalize to future periods.

## Future Improvements

- Validate on real delivery data.
- Add cross-validation.
- Compare Linear Regression with Random Forest.
- Use feature selection to remove redundant variables.
- Monitor model performance over time.

## Conclusion

This project demonstrates how ratios, date components,
nonlinear terms and interaction variables can improve
regression performance on a 35,000-record dataset.
