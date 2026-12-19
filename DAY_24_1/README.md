
# Student Attendance Portal — Level 24

An interactive Streamlit dashboard for historical student attendance analysis using Python, Pandas and Plotly.

## Features

- Generates 60,000 synthetic attendance records.
- Analyzes 600 students across 100 days.
- Interactive attendance status distribution.
- Daily and monthly attendance trends.
- Department-wise attendance comparison.
- Student attendance performance analysis.
- Filters for date, department and attendance status.
- CSV export for filtered records.
- Automated tests and GitHub Actions CI.
- Performance measurement and JSON reporting.

## Project Structure

```text
DAY_24/
├── app.py
├── main.py
├── requirements.txt
├── config/
│   └── settings.json
├── data/
├── reports/
├── src/
│   ├── __init__.py
│   ├── data_generator.py
│   └── dashboard_utils.py
└── tests/
    └── test_attendance.py
```

## Installation

Python 3.11 or later is recommended.

```bash
pip install -r requirements.txt
```

## Generate the dataset

```bash
python main.py
```

This creates:

- `data/attendance_60000.csv`
- `reports/performance.json`

The performance report records the number of processed records and the measured generation time.

## Run the dashboard

```bash
streamlit run app.py
```

## Run tests

```bash
python -m pytest tests/ -v
```

## Data definitions

- Present: student attended.
- Late: student attended but arrived late.
- Absent: student did not attend.
- Leave: excluded from the attendance-rate denominator.

Attendance rate:

`(Present + Late) / (Present + Late + Absent) * 100`

## Performance

The application generates and validates 60,000 records. Actual execution time is measured at runtime and stored in `reports/performance.json`.

Execution time depends on the machine and environment.

## Security

- No passwords, API keys or credentials are stored in source files.
- No external database credentials are required.
- Uploaded or generated data is validated before analysis.
- CSV exports are generated from filtered records.
- Configuration is stored separately from application logic.

## Trade-offs

- Synthetic data makes testing reproducible but does not represent actual institutional attendance.
- CSV storage is simple and portable but is not ideal for concurrent multi-user production workloads.
- Streamlit enables quick deployment but is less customizable than a dedicated frontend.
- Plotly provides interactive charts with additional browser rendering overhead.

## Deployment

Deploy using Streamlit Community Cloud:

1. Push the project to GitHub.
2. Open https://share.streamlit.io/
3. Connect your GitHub repository.
4. Set the app file path to `DAY_24/app.py`.
5. Deploy.

Generate and commit `DAY_24/data/attendance_60000.csv` before deployment, or add a deployment setup step to generate it automatically.
