# Student Attendance Portal - Level 21

## Project Overview

The Student Attendance Portal is a Python-based data analysis
application designed to process student attendance records,
calculate attendance percentages, identify students with low
attendance, and analyse attendance patterns.

The application processes 45,000 synthetic attendance records
using pandas, NumPy, SciPy, and scikit-learn.

## Level 21 Objectives

- Establish a Python environment with required data science libraries.
- Process 45,000 attendance records.
- Generate student-wise attendance reports.
- Validate input data.
- Perform statistical analysis.
- Apply K-Means clustering.
- Measure processing time and throughput.
- Automate testing using GitHub Actions.

## Technology Stack

- Python 3.11
- Pandas
- NumPy
- SciPy
- Scikit-learn
- Pytest
- GitHub Actions

## Project Structure

DAY_21/
- config/settings.json
- data/
- tests/test_attendance.py
- main.py
- data_processor.py
- requirements.txt
- README.md
- DESIGN.md

## Environment Setup

Install dependencies:

    pip install -r requirements.txt

## Running the Project

Run the entire application with one command:

    python main.py

## Dataset

The application generates:

- 500 students
- 90 attendance days
- 45,000 attendance records

Attendance statuses:

- Present
- Absent
- Late
- Leave

Approved leave days are excluded from the attendance denominator.
Late attendance counts as an attended day.

## Data Processing

The application performs:

1. Synthetic attendance generation.
2. Input validation.
3. Student-wise attendance calculations.
4. Low-attendance identification.
5. Statistical analysis using SciPy.
6. Student segmentation using K-Means.
7. CSV and JSON report generation.

## Machine Learning

K-Means clustering groups students based on:

- Attendance percentage
- Number of absences
- Number of late arrivals
- Number of leave days

StandardScaler is used before clustering.

## Statistical Analysis

The application uses the chi-square test of independence
to examine the association between department and low attendance.

A p-value below 0.05 indicates a statistically significant
association, subject to the assumptions of the test.

## Output Files

| File | Description |
|------|-------------|
| attendance_records.csv | Generated attendance data |
| student_attendance_summary.csv | Student-wise attendance |
| student_clusters.csv | Cluster assignments |
| low_attendance_students.csv | Students below threshold |
| attendance_analysis.json | Overall analysis and timings |

## Testing

Run:

    python -m pytest tests/ -v

Tests cover:

- Dataset generation
- Record count validation
- Missing values
- Invalid attendance statuses
- Duplicate records
- Invalid student IDs
- Invalid dates
- Attendance calculations
- Leave-day handling
- Statistical analysis
- K-Means clustering
- Edge cases

## Performance Measurement

The application uses time.perf_counter() to measure:

- Dataset generation time
- Processing time
- Overall execution time
- Records processed per second

Actual benchmark values are generated when the application
runs and are displayed in the terminal and JSON report.

No fixed benchmark result is assumed.

## GitHub Actions

GitHub Actions automatically:

- Installs Python dependencies.
- Verifies the required libraries.
- Runs pytest.
- Executes the application.
- Validates the 45,000-record dataset.
- Checks report generation.

## Security Checks

- Configuration is stored outside application code.
- No passwords, tokens, or API keys are required.
- Input columns and attendance statuses are validated.
- Duplicate student-date records are rejected.
- Output paths are restricted to the project directory.
- No external data is uploaded.

## Limitations

- The dataset is synthetic.
- Attendance patterns may not represent actual institutions.
- K-Means results depend on the selected features and cluster count.
- Chi-square results do not establish causation.
- The application is a data-processing prototype, not a
  production authentication-enabled institutional portal.

## Future Improvements

- Student and administrator login.
- Role-based access control.
- Database integration.
- Daily attendance entry.
- Web-based dashboard.
- Automated attendance notifications.
- Real-time attendance updates.
- Exportable PDF reports.

## Performance Trade-offs

- Pandas provides convenient tabular processing but consumes memory.
- NumPy improves numerical computation efficiency.
- StandardScaler improves feature comparability before clustering.
- K-Means is efficient for this dataset but requires choosing
  the number of clusters in advance.
- Statistical analysis provides useful associations but does
  not establish causal relationships.

## License

Educational project developed as part of a Data Science internship.
