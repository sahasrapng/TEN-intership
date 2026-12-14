# Food Delivery Tracker – SQL Joins

## Level 18

### Overview
A relational database project that uses structured SQL
INNER JOIN and OUTER JOIN operations to analyze
food delivery transactions.

### Features
- Customer database management.
- Restaurant database management.
- Order and payment relationships.
- SQL INNER JOIN.
- SQL LEFT OUTER JOIN.
- SQL RIGHT OUTER JOIN.
- SQL FULL OUTER JOIN.
- Multiple-table joins.
- Revenue aggregation.
- Database indexing.
- Query execution plan analysis.
- Performance benchmarking.
- Batch-based data generation.

### Dataset
Default benchmark:
- 30,000 customers.
- 1,000 restaurants.
- 30,000 orders.
- 28,000 payments.

The generator supports larger datasets through
configurable record counts and batch insertion.

### Installation

```bash
pip install -r requirements.txt
```

### Run the project

```bash
python main.py
```

### Run tests

```bash
PYTHONPATH=. pytest tests/ -v
```

### SQL Operations

1. INNER JOIN: matching records.
2. LEFT JOIN: all left-table records.
3. RIGHT JOIN: all right-table records.
4. FULL OUTER JOIN: all records from both tables.
5. Multi-table JOIN: combines four related tables.

### Performance Analysis

Measures execution time for each SQL query
and total application execution time.

Uses EXPLAIN QUERY PLAN to examine query execution.

### Security

- Parameterized SQL for user-supplied values.
- No hardcoded credentials.
- Foreign key validation.
- Duplicate payment prevention.
- Input count validation.
- Database operations use transactions.

### Trade-offs

SQLite is lightweight and easy to deploy.
Indexes improve join performance but consume
additional storage and increase write overhead.

Large joins may require additional memory
and processing time.

### Limitations

- Synthetic data does not represent every
  real-world delivery scenario.
- SQLite supports limited concurrent writes.
- Benchmark results depend on hardware.
- Very large joins can become expensive.

### Future Improvements

- PostgreSQL integration.
- Query optimization and indexing comparisons.
- Parallel data generation.
- Real-time delivery analytics.
- Dashboard for SQL performance metrics.
