# Job Board Platform – Level 31

## Overview
Level 31 introduces statistical analysis to the Job Board Platform. The system processes 95,000 job records and identifies relationships, salary distributions, skewness and statistically significant differences.

## New Features
- Scatter plots for salary and application trends.
- Boxplots for salary distributions by job type and experience.
- Skewness measurement and interpretation.
- Outlier identification using the IQR method.
- One-way ANOVA verification studies.
- Execution-time and memory monitoring.
- Automated statistical report generation.

## Dataset
The dataset contains:
- Job ID
- Job title
- Company
- Location
- Job type
- Experience level
- Salary
- Posting age
- Application count
- Remote availability

Target dataset size: **95,000 records**.

## Installation
```bash
pip install -r requirements.txt
```

## Execution
```bash
python main.py --config config.json
```

## Testing
```bash
python -m pytest -v
```

## Output Files
- `data/job_board_analytics.csv`
- `reports/salary_scatter.png`
- `reports/posting_trend_scatter.png`
- `reports/salary_boxplot.png`
- `reports/experience_boxplot.png`
- `reports/statistical_report.json`
- `reports/performance.json`

## Statistical Methods

### Scatter Analysis
Examines relationships between salary, applications and posting age.

### Boxplot Analysis
Identifies median salary, distribution spread and potential outliers.

### Skewness
Measures the asymmetry of salary distributions across job categories.

### ANOVA
Compares average salaries across job types and experience levels using a 0.05 significance threshold.

## Design Decisions
- NumPy provides reproducible synthetic data generation.
- Pandas handles large tabular datasets.
- SciPy performs statistical verification.
- Matplotlib generates analytical plots.
- JSON configuration separates settings from implementation.
- Pytest validates functionality and edge cases.

## Error Handling
The pipeline checks missing columns, duplicate identifiers, invalid salary values, invalid record counts and invalid statistical configurations.

## Performance
Execution time and peak traced Python memory are recorded in `reports/performance.json`.

Actual measurements are generated during execution rather than estimated.

## Security
GitHub Actions runs pip-audit to identify vulnerable dependencies.

## Trade-offs
- Synthetic data enables reproducible testing but does not represent actual labour-market conditions.
- Scatter plots use transparency to reduce visual clutter.
- ANOVA is computationally efficient but requires assumption checks.
- IQR outlier detection can flag legitimate high salaries.
- Statistical significance does not establish causation.

## CI/CD
GitHub Actions runs automated tests, Python compilation, security checks and the 95,000-record benchmark on pushes and pull requests.

## Level 31 Completion
The project combines data generation, statistical analysis, visualization, validation, performance monitoring and automated quality checks in one reproducible pipeline.
