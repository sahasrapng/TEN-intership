
# Design Notes – Level 34

## Architecture
Modular relational database architecture.

## Database Design
Four related tables:
Customers, Events, Bookings and Payments.

## SQL Query Design
Explicit JOIN conditions and table aliases
are used to improve readability and maintainability.

## INNER JOIN
Combines matching booking, customer and event records.

## LEFT OUTER JOIN
Preserves all bookings, including unpaid bookings.

## RIGHT OUTER JOIN
Preserves all booking records from the right-side table.

## FULL OUTER JOIN
Preserves matching and unmatched booking/payment records.

## Indexing
Indexes are created on frequently joined columns.

## Data Generation
Python random module generates reproducible synthetic data
using an externally configured seed.

## Performance Monitoring
time.perf_counter measures individual SQL query durations.

## Error Handling
- Missing configuration validation.
- Invalid record count validation.
- Invalid percentage validation.
- Database transaction rollback.
- SQLite execution error handling.
- SQLite version compatibility checks.

## Testing
Pytest verifies table creation, indexes,
JOIN correctness, unmatched records and benchmarks.
