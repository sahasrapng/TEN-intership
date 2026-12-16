
# Student Attendance Portal - Level 21_1

## Project Overview

The Student Attendance Portal is a Python-based data analysis
application that generates and processes student attendance
records while extracting structural HTML tables from configured
public web portals using BeautifulSoup.

The application handles 45,000 synthetic attendance records
and supports statistical analysis, machine learning clustering,
and automated web table extraction.

## Level 21_1 Objectives

- Establish a Python environment with required libraries.
- Extract structural tables using BeautifulSoup.
- Fetch public HTML pages using Requests.
- Convert HTML tables into pandas DataFrames.
- Process 45,000 attendance records.
- Calculate student attendance percentages.
- Identify low-attendance students.
- Perform statistical analysis using SciPy.
- Apply K-Means clustering using scikit-learn.
- Measure execution and scraping time.
- Automate tests using GitHub Actions.

## Technology Stack

- Python 3.11
- Pandas
- NumPy
- SciPy
- Scikit-learn
- BeautifulSoup4
- Requests
- Pytest
- GitHub Actions

## Project Structure

DAY_21_1/
- config/settings.json
- data/
- tests/test_attendance.py
- tests/test_scraper.py
- scraper.py
- data_processor.py
- main.py
- requirements.txt
- README.md
- DESIGN.md

## Environment Setup

Install the dependencies:

    pip install -r requirements.txt

## Running the Application

Execute:

    python main.py

## Attendance Dataset

The synthetic dataset contains:

- 500 students
- 90 days
- 45,000 attendance records

Attendance statuses:

- Present
- Absent
- Late
- Leave

Approved leave days are excluded from the attendance denominator.
Late attendance counts as attended.

## Web Scraping

BeautifulSoup extracts structural HTML tables from configured
public web portals.

The scraper supports:

- Table detection
- Header extraction
- Row extraction
- Missing header handling
- Inconsistent row widths
- Empty table handling
- Multiple tables per webpage
- CSV export
- HTTP error handling
- Request timeouts
- Response size limits

### Configuring a Public Portal

Edit config/settings.json.

Add the public portal URL and domain:

    "scraping_enabled": true,
    "table_urls": [
        "https://example.com/public-table"
    ],
    "allowed_domains": [
        "example.com"
    ]

Replace the example with an actual permitted public portal.

The domain must match the URL hostname or its subdomain.

Scraping is disabled by default until URLs are configured.

## Attendance Processing

The application performs:

1. Synthetic attendance generation.
2. Dataset validation.
3. Attendance percentage calculations.
4. Low-attendance identification.
5. Chi-square statistical analysis.
6. K-Means student clustering.
7. CSV report generation.

## Statistical Analysis

SciPy chi-square test of independence examines the association
between department and low attendance.

A p-value below 0.05 indicates statistical significance,
subject to the test assumptions.

## Machine Learning

K-Means clustering groups students based on:

- Attendance percentage
- Absent days
- Late days
- Leave days

StandardScaler normalizes the input features before clustering.

## Output Files

| File | Purpose |
|---|---|
| attendance_records.csv | Generated attendance data |
| student_attendance_summary.csv | Student attendance summary |
| student_clusters.csv | Cluster assignments |
| low_attendance_students.csv | Low-attendance students |
| attendance_analysis.json | Statistical and performance results |
| scraped_tables_summary.json | Scraping summary |
| scraped_tables/ | Extracted HTML tables |

## Testing

Run all tests:

    python -m pytest tests/ -v

Tests include:

- Attendance generation
- Input validation
- Invalid student IDs
- Missing values
- Duplicate records
- Attendance calculations
- Statistical analysis
- K-Means clustering
- URL validation
- HTTPS restrictions
- Domain restrictions
- Private IP rejection
- HTML table extraction
- Missing table headers
- Inconsistent row widths
- HTTP errors
- Network failures
- CSV export

## Performance Measurement

The application uses time.perf_counter() to measure:

- Dataset generation time
- Attendance processing time
- Web scraping time
- Total execution time
- Records processed per second

Actual timings are generated during execution.

## GitHub Actions

The workflow automatically:

- Installs dependencies.
- Verifies required libraries.
- Runs pytest.
- Executes the application.
- Validates the 45,000-record dataset.
- Verifies report generation.

## Security Checks

- HTTPS-only web requests.
- Explicit domain allowlist.
- Public IP validation.
- Redirects disabled.
- Request timeouts.
- Maximum response size.
- Output path validation.
- Input validation.
- No hardcoded credentials.
- No login or CAPTCHA bypassing.

## Trade-offs

- BeautifulSoup handles HTML structure but does not execute JavaScript.
- Requests is lightweight but cannot access dynamically rendered tables.
- Pandas simplifies table processing but uses memory.
- K-Means requires a predefined cluster count.
- Chi-square identifies associations, not causation.
- Public portal structures can change and require scraper updates.

## Future Improvements

- Support JavaScript-rendered tables where permitted.
- Add database integration.
- Build an interactive attendance dashboard.
- Add scheduled public data extraction.
- Support additional statistical tests.
- Generate PDF attendance reports.
- Add administrator authentication and role-based access.

## Performance and Scalability

The project is designed to process 45,000 attendance records.
Execution timings and throughput are recorded during every run.

## License

Educational project developed as part of a Data Science internship.
