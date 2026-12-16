# Student Attendance Portal - Design Notes

## 1. Architecture

The application follows a modular architecture.

main.py
    Application entry point and report generation.

data_processor.py
    Data generation, validation, statistical analysis,
    attendance calculations, and clustering.

config/settings.json
    External application configuration.

tests/test_attendance.py
    Unit and edge-case testing.

## 2. Data Flow

1. Load configuration.
2. Generate 45,000 attendance records.
3. Validate dataset structure and values.
4. Calculate attendance percentages.
5. Identify low-attendance students.
6. Perform chi-square analysis.
7. Apply K-Means clustering.
8. Measure execution time.
9. Generate CSV and JSON reports.

## 3. Attendance Calculation

Attendance percentage:

(attended days / eligible days) * 100

Present and Late count as attended.
Approved Leave is excluded from eligible days.

## 4. Machine Learning Design

Algorithm: K-Means clustering.

Features:
- Attendance percentage
- Absent days
- Late days
- Leave days

StandardScaler is applied before clustering.

Three clusters are used by default.

## 5. Statistical Design

SciPy chi-square test of independence is used
to examine department and low-attendance associations.

Significance level: 0.05.

## 6. Error Handling

- Missing configuration errors.
- Missing columns.
- Invalid statuses.
- Duplicate attendance records.
- Invalid dates.
- Invalid student IDs.
- Empty datasets.
- Invalid clustering input.
- Invalid output paths.

## 7. Performance Design

time.perf_counter() measures generation,
processing, and total execution time.

Throughput is measured in records per second.

## 8. Security Design

- No credentials stored in source code.
- Configuration separated from application logic.
- Output paths restricted to the project directory.
- Input validation before processing.
- No external network requests.

## 9. Limitations

Synthetic data does not represent actual
student attendance behaviour.

Clustering is exploratory and should not
be used for disciplinary decisions.

Chi-square analysis identifies association,
not causation.
