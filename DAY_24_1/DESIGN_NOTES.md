
# Design Notes — Level 24

## Architecture

The project separates data generation, validation, dashboard calculations and presentation.

- `data_generator.py`: configuration loading, synthetic data generation and validation.
- `dashboard_utils.py`: reusable attendance calculations.
- `main.py`: dataset generation and performance measurement.
- `app.py`: Streamlit dashboard and interactive charts.
- `tests/`: automated tests for core functionality.

## Data design

The dataset contains 60,000 records, representing 600 students over 100 days.

Each record includes:
- Student ID
- Date
- Department
- Academic year
- Attendance status

## Dashboard design

The dashboard uses:
- Streamlit for page layout, filters and data tables.
- Plotly for interactive visualizations.
- Pandas for filtering, grouping and aggregation.

## Input validation

The validation layer checks:
- Required columns.
- Empty datasets.
- Missing values.
- Supported attendance statuses.
- Valid date data types.

## Performance measurement

`time.perf_counter()` measures dataset generation and validation time.

The results are saved in `reports/performance.json`.

## Testing strategy

Tests cover:
- 60,000-record generation.
- Required columns and data validation.
- Missing and invalid data.
- Attendance calculations.
- Leave exclusion.
- Daily and monthly aggregation.
- Student summaries.
- Empty and edge-case datasets.

## Security review

- No hardcoded secrets.
- No execution of uploaded Python code.
- No database credentials.
- Data validation before calculations.
- Generated reports stay within the project directories.

## Trade-offs

CSV is used for simplicity and portability. For larger production deployments, a database and paginated queries would be preferable.
