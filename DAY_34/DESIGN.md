
# Design Notes – Level 34

## Architecture
The application follows a modular pipeline architecture.

## Data Generation
NumPy generates reproducible synthetic booking records
using a configurable random seed.

## Dirty Data
Missing values, duplicate booking IDs and extreme
ticket prices are introduced to simulate real-world data.

## Data Cleaning
Pandas is used for duplicate removal, type conversion
and missing-value handling.

## Forward Fill
Uses the previous available observation to fill missing data.

## Backward Fill
Uses the next available observation to fill missing data.

## Standard Deviation
Sample standard deviation measures the spread of booking
attributes around their mean.

## Outlier Detection
The interquartile range method identifies unusually
high or low ticket prices.

## Performance Monitoring
time.perf_counter measures execution duration.
tracemalloc records Python-traced memory usage.

## Error Handling
- Invalid configuration values are rejected.
- Missing required columns are detected.
- Unsupported fill strategies are rejected.
- Invalid numeric values are converted to missing values.

## Testing
Pytest validates generation, cleaning, statistics
and complete pipeline execution.
