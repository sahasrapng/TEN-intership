
# Student Attendance Portal - Level 21_1 Design Notes

## 1. Architecture

The application uses a modular architecture.

main.py:
Application entry point, integration and report generation.

data_processor.py:
Data generation, validation, attendance calculations,
statistical analysis and clustering.

scraper.py:
Public portal requests, HTML parsing and table extraction.

config/settings.json:
External configuration.

tests/:
Attendance and web scraping test suites.

## 2. Web Scraping Workflow

1. Read configured public portal URLs.
2. Validate HTTPS and approved domains.
3. Check public IP resolution.
4. Send HTTP requests with a timeout.
5. Check response status and content type.
6. Enforce response-size limits.
7. Parse HTML with BeautifulSoup.
8. Identify structural table elements.
9. Extract headers and row values.
10. Normalize inconsistent rows.
11. Convert tables into DataFrames.
12. Save extracted tables as CSV files.

## 3. Attendance Processing

1. Generate 45,000 synthetic records.
2. Validate input data.
3. Calculate attendance percentages.
4. Identify low-attendance students.
5. Perform chi-square analysis.
6. Apply K-Means clustering.
7. Generate reports.

## 4. Attendance Calculation

Attendance percentage:

(attended days / eligible days) * 100

Present and Late count as attended.
Approved Leave is excluded from eligible days.

## 5. Machine Learning

Algorithm: K-Means.

Features:
- Attendance percentage
- Absent days
- Late days
- Leave days

StandardScaler is applied before clustering.

## 6. Statistical Analysis

SciPy chi-square test of independence.

Significance level: 0.05.

## 7. Error Handling

- Invalid URLs
- Unapproved domains
- Private IP addresses
- HTTP errors
- Network failures
- Empty HTML
- Missing tables
- Missing headers
- Inconsistent table rows
- Invalid attendance data
- Duplicate records
- Invalid configuration
- Output path violations

## 8. Performance

time.perf_counter() measures dataset generation,
attendance processing, scraping and total execution time.

Throughput is calculated in records per second.

## 9. Security

- HTTPS-only requests
- Domain allowlisting
- Public IP checks
- Redirects disabled
- Request timeout
- Response size restriction
- No embedded credentials
- Restricted output paths

## 10. Trade-offs

BeautifulSoup is lightweight but cannot execute JavaScript.

Requests is suitable for static public HTML pages.

Pandas simplifies data transformation but requires memory.

K-Means requires a predefined cluster count.

Statistical associations do not prove causation.

## 11. Future Improvements

- Dynamic webpage extraction
- Database integration
- Interactive dashboards
- Automated scraping schedules
- PDF reports
- Role-based access control
