
# Trade-offs Report – Level 34

## 1. INNER JOIN
Advantage:
Returns only matching records.

Trade-off:
Excludes unmatched bookings and customers.

## 2. LEFT OUTER JOIN
Advantage:
Preserves all booking records.

Trade-off:
Can produce NULL payment fields.

## 3. RIGHT OUTER JOIN
Advantage:
Preserves every record from the right-side table.

Trade-off:
Requires SQLite 3.39.0 or newer.

## 4. FULL OUTER JOIN
Advantage:
Identifies matching and unmatched records
from both tables.

Trade-off:
May require additional processing and memory
compared with simpler joins.

## 5. Indexing
Advantage:
Improves lookup and join performance.

Trade-off:
Requires additional storage and increases
database write overhead.

## 6. SQLite
Advantage:
Lightweight, portable and requires no database server.

Trade-off:
Not intended for every high-concurrency
multi-user production workload.

## 7. Synthetic Data
Advantage:
Reproducible testing without private customer information.

Trade-off:
Does not represent all real booking patterns.

## 8. Performance Measurement
Advantage:
Provides individual SQL query execution timings.

Trade-off:
Results depend on hardware, cache state,
database size and system load.

## Conclusion
The project demonstrates structured relational
queries, outer join handling, indexing,
scalability considerations and SQL performance analysis.
