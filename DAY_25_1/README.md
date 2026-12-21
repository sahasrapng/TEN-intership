
# Personal Finance Tracker – Level 25.1

A Python-based Personal Finance Tracker with financial analytics, anomaly detection, and a BeautifulSoup public-portal table scraper.

## Level 25.1 objectives

- Establish an environment using pandas, NumPy, SciPy and scikit-learn.
- Extract structural HTML tables using BeautifulSoup.
- Process up to 65,000 finance transactions.
- Support up to 65,000 scraped table records across configured URLs.
- Measure execution time and processing throughput.
- Validate inputs and handle errors.
- Automate tests and security checks using GitHub Actions.

## Project structure

```text
DAY_25_1/
├── app.py
├── main.py
├── scrape_portals.py
├── config.json
├── requirements.txt
├── README.md
├── .gitignore
├── data/
├── reports/
├── src/
│   ├── __init__.py
│   ├── data_generator.py
│   ├── finance_tracker.py
│   └── portal_scraper.py
└── tests/
    ├── __init__.py
    ├── conftest.py
    ├── test_finance_tracker.py
    └── test_portal_scraper.py
```

## Environment setup

Python 3.11 is recommended.

Install dependencies:

```bash
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
```

## Run the finance tracker

From inside DAY_25_1:

```bash
python main.py
```

This generates 65,000 synthetic transactions, saves the CSV, runs financial analysis and creates a performance report.

## Launch the dashboard

```bash
streamlit run app.py
```

## Run the public portal scraper

First edit config.json.

Example configuration:

```json
"scraper": {
    "target_urls": [
        "https://example.com/public-data"
    ],
    "allowed_domains": [
        "example.com"
    ],
    "max_records": 65000,
    "timeout": 15,
    "delay_seconds": 1,
    "user_agent": "PersonalFinanceResearchBot/1.0",
    "respect_robots": true,
    "output_file": "data/portal_tables.csv",
    "performance_file": "reports/scraper_performance.json"
}
```

Replace the example URL with a real public portal URL whose terms permit automated access. The domain must match the allowlist.

Run:

```bash
python scrape_portals.py
```

The scraper:
1. Validates configured URLs.
2. Checks robots.txt when enabled.
3. Requests permitted pages.
4. Extracts HTML table headers and rows.
5. Adds source URL and row metadata.
6. Saves results to CSV.
7. Records elapsed time and errors.

The scraper extracts HTML tables, not JavaScript-rendered tables or authenticated/private content.

## Run automated tests

```bash
python -m pytest tests/ -v
```

## Performance benchmarking

The finance benchmark processes 65,000 generated records and records:
- Number of records processed
- Execution duration
- Records processed per second
- Summary statistics
- Number of categories and months

The scraper benchmark records:
- Number of extracted records
- Total elapsed time
- Records per second
- Number of requested pages
- Page-level errors

Actual execution times depend on the machine, network, portal response times and page size. Reports are generated when the commands run; no benchmark result is assumed in advance.

## Output files

| File | Purpose |
|---|---|
| data/transactions.csv | Generated finance transactions |
| data/portal_tables.csv | Extracted public portal tables |
| reports/finance_performance.json | Finance benchmark |
| reports/scraper_performance.json | Scraper benchmark |

## Input validation

- Required transaction columns are checked.
- Invalid dates and amounts are rejected.
- Negative and infinite amounts are rejected.
- Duplicate transaction IDs are rejected.
- Invalid transaction types are rejected.
- Scraper URLs must use HTTP or HTTPS.
- Scraper domains must be allowlisted.
- Non-public IP addresses are rejected.
- Record limits, timeouts and delays are validated.

## Error handling

- Invalid finance data raises FinanceDataError.
- Invalid scraper configuration raises ScraperError.
- Individual page request failures are recorded without stopping other pages.
- Redirects are refused instead of followed automatically.
- Robots policy failures prevent page access.
- Missing output directories are created automatically.

## Design notes

- pandas handles tabular data and aggregation.
- NumPy generates reproducible synthetic transactions.
- SciPy is used for statistical analysis dependencies and can support future statistical anomaly analysis.
- scikit-learn provides IsolationForest anomaly detection.
- BeautifulSoup parses structural HTML tables.
- requests handles HTTP communication.
- Streamlit and Plotly provide interactive visualizations.
- JSON keeps configuration separate from application code.
- pytest validates expected behavior and edge cases.

## Security checks

- No credentials or API keys are embedded in source files.
- Only explicitly configured domains are accepted.
- HTTP requests have a timeout.
- Redirects are not followed automatically.
- Robots.txt is respected when enabled.
- Dependency vulnerabilities are checked using pip-audit.
- Uploaded CSV files have a configured size limit.

Only scrape public pages where automated access is permitted. Domain allowlisting is not a substitute for reviewing website terms or access restrictions.

## Trade-offs report

| Decision | Benefit | Trade-off |
|---|---|---|
| BeautifulSoup | Simple structural HTML parsing | Does not execute JavaScript |
| pandas | Efficient tabular processing | Uses memory for in-memory datasets |
| IsolationForest | Detects unusual transactions | Results depend on contamination settings |
| CSV output | Portable and easy to inspect | Less suitable for concurrent database workloads |
| Domain allowlist | Restricts configured destinations | Requires manual configuration |
| Robots checking | Respects published crawl rules | Some sites may block access when robots.txt cannot be checked |

## Production-readiness checklist

- [x] External configuration
- [x] Input validation
- [x] Error handling
- [x] Edge-case tests
- [x] 65,000-record benchmark support
- [x] Performance reports
- [x] Security dependency audit
- [x] Automated tests
- [x] One-command finance data generation
- [x] Separate scraper execution command
- [x] GitHub Actions CI

## Limitations

- The scraper requires configured public URLs.
- Some portals use JavaScript instead of static HTML tables.
- Table structures can change without notice.
- Actual scraped record counts depend on source availability.
- Scraper throughput depends on network conditions and website response times.
