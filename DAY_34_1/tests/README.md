
# Event Ticket Booking Platform – Level 34

## Overview
A relational database project implementing structured
SQL INNER JOIN and OUTER JOIN queries on synthetic
event ticket booking data.

## Level 34 Objectives
- Process 110,000 booking records.
- Create Customers, Events, Bookings and Payments tables.
- Implement INNER JOIN.
- Implement LEFT OUTER JOIN.
- Implement RIGHT OUTER JOIN.
- Implement FULL OUTER JOIN.
- Identify matching and unmatched records.
- Measure individual query execution times.
- Record query result counts.
- Create indexes for join columns.

## Technologies
- Python 3.11
- SQLite
- SQL
- Pandas
- NumPy
- SciPy
- Scikit-learn
- Pytest
- GitHub Actions
- pip-audit

## Installation

    pip install -r requirements.txt

## Execution

    python main.py --config config.json

## Testing

    python -m pytest -v

## Security Audit

    pip-audit -r requirements.txt

## Database Tables

1. Customers – customer information.
2. Events – event information.
3. Bookings – ticket booking transactions.
4. Payments – payment transaction details.

## SQL Operations

INNER JOIN:
Returns matching records across related tables.

LEFT OUTER JOIN:
Returns all bookings and matching payments.

RIGHT OUTER JOIN:
Returns all bookings from the right-side table
and matching payment records.

FULL OUTER JOIN:
Returns matched and unmatched records from both tables.

## Performance Optimization
- Indexes on booking customer IDs.
- Indexes on booking event IDs.
- Indexes on payment booking IDs.
- Individual query execution timing.
- Result counting without retaining complete
  result sets in application memory.

## Performance Reports
reports/join_performance.json

reports/join_results.json

## Database
data/event_bookings.db

## Automation
GitHub Actions runs the SQL pipeline, automated
tests and dependency security audit on every
push and pull request to main.

## Scalability
The current benchmark configuration processes
110,000 bookings. Indexed join queries are designed
for larger relational datasets, including
multi-million-row workloads.
