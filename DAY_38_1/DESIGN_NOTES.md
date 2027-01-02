# Design Notes – Level 38

## Objective

Implement structured SQL INNER and OUTER JOIN queries for a
large-scale movie recommendation database.

## Database design

The database contains:

- movies
- users
- genres
- movie_genres
- ratings
- watch_history

Primary keys uniquely identify records. Foreign keys define
relationships between movies, users, genres, ratings, and
watch-history records.

## Data scale

Default configuration:

- 130,000 movies
- 130,000 users
- 1,300,000 ratings
- 1,300,000 watch-history records
- 130,000 movie-genre relationships
- 8 genres

Total records are reported after generation.

## SQL joins

INNER JOIN returns records with matching relationships.

LEFT OUTER JOIN retains all records from the left table.

RIGHT OUTER JOIN is represented by reversing the table order
and using LEFT JOIN.

FULL OUTER JOIN is implemented using two LEFT JOIN queries
combined with UNION ALL, selecting unmatched rows from the
second query.

## Performance optimization

- Indexes are created on frequently joined columns.
- Data is inserted in batches.
- Query output is limited to configured sample sizes.
- Query execution and generation are timed separately.
- SQLite foreign-key enforcement is enabled.

## Validation and error handling

- Required settings are validated.
- Record counts and batch sizes must be positive integers.
- Database operations are committed transactionally.
- Failed generation triggers a rollback.
- Database connections are closed in a finally block.
- Database integrity is checked after execution.

## Testing

Tests cover:

- Configuration validation
- Invalid and missing settings
- Database schema creation
- Record counts
- Batch insertion
- All join query execution
- LEFT JOIN unmatched records
- FULL JOIN unmatched records
- Invalid query limits
- Report generation

## Trade-offs

- SQLite is lightweight and requires no separate database server.
- SQLite is suitable for this reproducible test workload, but
  concurrent write-heavy production workloads may need a
  server-based database.
- Indexes improve join lookups but increase storage and insertion
  overhead.
- Query limits reduce memory consumption but return only samples.
- Synthetic records provide repeatability but do not represent
  real user behavior.
- RIGHT and FULL JOIN equivalents improve compatibility with
  SQLite versions that do not support those join keywords.

## Future improvements

- Add query-plan analysis using EXPLAIN QUERY PLAN.
- Compare indexed and non-indexed query performance.
- Add real movie catalogue data.
- Add recommendation ranking and filtering.
- Benchmark with PostgreSQL for larger production workloads.
