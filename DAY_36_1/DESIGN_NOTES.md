# Design Notes – Level 36

## Architecture

The project separates data generation, validation,
analytics, dashboard rendering, and testing.

## Data Generation

NumPy generates 1,20,000 reproducible booking records.

## Analytics

Pandas performs aggregation by month, date,
event category, ticket type, and payment method.

## Visualization

Streamlit provides the interactive dashboard.
Plotly renders interactive charts with hover details.

## Input Validation

Checks include:
- Missing columns.
- Missing values.
- Invalid numeric values.
- Duplicate booking IDs.
- Negative quantities.
- Invalid discounts.
- Invalid booking dates.

## Performance

time.perf_counter() measures generation,
validation, and total execution time.

## Configuration

Record count, random seed, dates, and output paths
are maintained in config.json.

## Testing

Pytest verifies data generation, validation,
analytics, and edge cases.
