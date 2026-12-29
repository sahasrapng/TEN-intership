
# Trade-offs Report – Level 34

## 1. Forward Fill and Backward Fill
Advantage:
Preserve existing observations without discarding records.

Trade-off:
Can propagate unrelated observations across booking records.
Filling is therefore limited to selected columns.

## 2. Duplicate Removal
Advantage:
Prevents repeated booking IDs from affecting analysis.

Trade-off:
Keeping the first occurrence may discard later corrections.

## 3. Standard Deviation
Advantage:
Provides a measurable indication of data variability.

Trade-off:
Extreme values can increase standard deviation.

## 4. IQR Outlier Detection
Advantage:
Does not assume normally distributed data.

Trade-off:
Legitimate expensive tickets may be classified as outliers.
Outliers are reported, not automatically deleted.

## 5. Memory Usage
Advantage:
Provides visibility into Python memory consumption.

Trade-off:
tracemalloc measures traced Python allocations,
not total operating-system memory.

## 6. Synthetic Data
Advantage:
Reproducible datasets allow repeatable testing.

Trade-off:
Synthetic records cannot fully represent real booking behaviour.

## 7. Performance
Advantage:
Execution time and memory usage are recorded.

Trade-off:
Performance varies with hardware and system load.

## Conclusion
The project prioritizes reproducibility, data quality,
modularity and transparent performance measurement.
