
# Personal Finance Tracker – Level 27

## Objective
Perform statistical analysis on 75,000 synthetic financial records.

## Features
- Income vs expenses scatter plots
- Income vs savings scatter plots
- Category-wise expense boxplots
- Skewness identification
- One-way ANOVA verification
- Performance and memory measurement
- Streamlit dashboard
- CSV export

## Technologies
- Python
- Pandas
- NumPy
- SciPy
- Matplotlib
- Seaborn
- Streamlit
- Pytest

## Installation

pip install -r requirements.txt

## Execute

python main.py

## Dashboard

streamlit run app.py

## Testing

python -m pytest tests/ -v

## Security Audit

pip-audit -r requirements.txt

## Dataset

75,000 synthetic financial records.

## Statistical Interpretation

Skewness:
- Above 0.5: Positive skew
- Below -0.5: Negative skew
- Between -0.5 and 0.5: Approximately symmetric

ANOVA:
- Null hypothesis: Category means are equal.
- Alternative hypothesis: At least one category mean differs.
- Significance level: 0.05.
- p-value below 0.05: Reject null hypothesis.

ANOVA does not identify which specific categories
differ. Pairwise post-hoc testing is needed for that.

## Performance

Execution time and memory usage are saved in:

reports/performance.json

Actual timing depends on the system.

## Output Files

- personal_finance_75000.csv
- scatter_trends.png
- expense_boxplots.png
- skewness.csv
- anova_results.json
- performance.json

## Security

- Synthetic data only.
- No hardcoded credentials.
- Dataset and generated reports excluded from Git.
- Dependency audit using pip-audit.

## Design Trade-offs


## Security Audit Note

- pytest vulnerability: Resolved by upgrading to pytest 9.0.3 or later.
- Pillow vulnerability: CVE-2026-137940.
- Installed Pillow version: 13.0.0.
- Status: Upstream fix merged, but fixed PyPI release not yet available.
- The affected functionality is Pillow ImageMath integer division/modulo.
- This project does not intentionally use Pillow ImageMath.
- Recheck the dependency when Pillow 13.1.0 or later becomes available.


- Plot sampling improves dashboard responsiveness.
- Statistical calculations use the complete dataset.
- Synthetic data makes testing reproducible.
- CSV provides simple portability.
- ANOVA assumes independent observations,
  approximately normal within-group residuals,
  and comparable variances.
