## Level 30 - SQL Join Benchmarking

### Overview
Extended the Job Board Platform with relational SQL
queries across large synthetic datasets.

### Dataset
- 1,000,000 job records
- 2,000,000 application records
- 100,000 company records
- 90,000 application records per benchmark

### SQL Operations
- INNER JOIN
- LEFT OUTER JOIN
- RIGHT OUTER JOIN (reversed LEFT JOIN)
- FULL OUTER JOIN

### Performance
Each join records:
- Number of returned rows
- Query execution time
- Total pipeline execution time
- Peak traced Python memory

### Database Optimization
- Primary keys
- Foreign keys
- Indexed join columns
- Batch insertion
- Transaction-based data generation

### Testing
Tests cover:
- Database creation
- Multi-table record generation
- Inner and outer joins
- Unmatched records
- Index verification
- Benchmark execution
- Invalid configuration
- Edge cases

### Security
- Parameterized SQL queries
- No hardcoded credentials
- Configuration separated from code
- Dependency vulnerability auditing
- Read-only GitHub Actions permissions

### Design Notes
The SQL module separates database creation,
data generation and query benchmarking.

### Trade-offs
SQLite provides a lightweight local database.
For production multi-user workloads, PostgreSQL
or another server database may be more appropriate.

Indexes improve join performance but increase
database storage and insertion overhead.

The CI workflow uses a smaller smoke-test dataset;
the default local configuration creates the full
multi-million-record dataset.

Memory measurements use tracemalloc and do not
represent total SQLite process memory.
