# Food Delivery Tracker – Level 19

## Overview

A Python-based Food Delivery Tracker that analyses synthetic
food delivery records using statistical techniques.

The project processes 35,000 records and studies delivery
patterns, order values, delivery times and delivery zones.

## Features

- Generates 35,000 synthetic delivery records.
- Scatter plots for identifying relationships and trends.
- Boxplots for comparing distributions and identifying outliers.
- Skewness calculations for numerical variables.
- One-way ANOVA for comparing average delivery times across zones.
- Automated input validation and error handling.
- Performance measurement for generation and analysis.
- Automated testing through GitHub Actions.

## Project Structure

- generate_data.py: Generates the dataset.
- analysis.py: Performs statistical analysis.
- main.py: Runs the complete application.
- config.json: Stores external configuration.
- tests/: Contains automated tests.
- plots/: Stores generated charts.
- output/: Stores analysis reports.
- data/: Stores generated CSV data.

## Installation

Install Python 3.11 or later.

Install dependencies:

    pip install -r requirements.txt

## Run

Execute the complete application:

    python main.py

## Run Tests

    pytest tests/ -v

## Statistical Methods

### Scatter plots

Studies the relationship between:
- Distance and delivery time.
- Order value and delivery time.

### Boxplots

Compares:
- Delivery time across delivery zones.
- Order value across payment methods.

### Skewness

Measures distribution asymmetry for delivery time,
order value and distance.

### ANOVA

Uses one-way ANOVA to test whether average delivery
times differ across delivery zones.

Significance level: 0.05.

A p-value below 0.05 indicates statistically significant
evidence that at least one group mean differs.

## Performance Testing

Default dataset size: 35,000 records.

The application records:
- Dataset generation time.
- Analysis time.
- Total measured execution time.

Actual timings are printed when the program runs.
They depend on the machine and execution environment.

## Security Checks

- No hardcoded credentials or API keys.
- Configuration is separated from application code.
- No external user-supplied code is executed.
- Input columns and numeric values are validated.
- Generated files are written to project directories.

## Design Notes

The project separates data generation, analysis and
application execution into independent modules.

This improves maintainability, testing and reuse.

## Trade-offs and Limitations

- Synthetic records may not represent real customer behaviour.
- ANOVA assumes independent observations and approximately
  normal residuals within groups, with comparable variances.
- Outliers can affect statistical results.
- Scatter plots can become crowded with large datasets.
- Correlation or visual trends do not prove causation.

## Future Improvements

- Use real-world delivery datasets.
- Add regression analysis.
- Perform ANOVA assumption checks.
- Apply transformations to highly skewed variables.
- Add interactive dashboards.
- Compare statistical results across different periods.

## Conclusion

The project demonstrates statistical analysis,
visualization, validation, automated testing and
performance measurement on 35,000 food delivery records.
