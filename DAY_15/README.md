# E-commerce Product Catalogue – Level 15

## Overview
A statistical analysis project that evaluates
15,000 synthetic e-commerce product records.

## Features
- Scatter plot analysis
- Boxplots and outlier identification
- Numerical skewness analysis
- One-way ANOVA verification
- Automated input validation
- Performance benchmarking
- Automated pytest testing
- GitHub Actions CI

## Technologies
- Python 3.11
- Pandas
- NumPy
- Matplotlib
- SciPy
- Pytest

## Installation

    pip install -r requirements.txt

## Run

    python run.py

## Run tests

    python -m pytest tests/ -v

## Output
- data/products.csv
- reports/analysis_report.json
- reports/scatter_price_sales.png
- reports/scatter_price_rating.png
- reports/scatter_stock_sales.png
- reports/product_boxplots.png

## Statistical Methodology

Skewness identifies asymmetry in numerical distributions.

ANOVA evaluates whether category means differ
significantly at a 0.05 significance level.

## Performance

The program generates and processes 15,000 records.
Execution time is recorded automatically.

## Security
- No embedded credentials
- Input validation
- Restricted output directories
- No unsafe dynamic code execution

## Limitations
- Synthetic data may not reflect real customers.
- ANOVA assumes independent observations and
  approximately normal residuals with equal variances.
- Multiple ANOVA tests increase false-positive risk.
- Boxplots identify potential outliers, not errors.

## Future Improvements
- Use real product datasets.
- Add Welch ANOVA for unequal variances.
- Add post-hoc comparisons.
- Implement database integration.
- Add interactive dashboards.
- Optimize large-scale processing.

## Author
Sahasra
