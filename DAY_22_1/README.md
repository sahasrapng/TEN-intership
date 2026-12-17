
# Student Attendance Portal - Level 22 SQL Joins

## Project Overview

This project demonstrates structured SQL joins using a
relational Student Attendance Portal database.

It processes 50,000 attendance records and supports
optional large-scale testing with 2 million records.

## Level 22 Objectives

- Create relational SQL tables.
- Perform INNER JOIN operations.
- Perform LEFT OUTER JOIN operations.
- Perform RIGHT OUTER JOIN operations.
- Perform FULL OUTER JOIN operations.
- Combine student, course and attendance information.
- Identify unmatched and missing records.
- Optimize queries using database indexes.
- Measure SQL query execution time.
- Generate performance reports.

## Technologies

- Python 3.11
- SQLite
- SQL
- Pytest

## Database Tables

### Students

Stores student ID, name, department and year.

### Courses

Stores course ID, course name and credits.

### Enrollments

Connects students with their enrolled courses.

### Attendance

Stores attendance IDs, student IDs, course IDs,
dates and attendance statuses.

## Installation

    pip install -r requirements.txt

## Run the Project

Generate and query 50,000 attendance records:

    python main.py

Run the optional two-million-record test:

    python main.py --large-scale

## SQL Operations

### INNER JOIN

Returns matching records from related tables.

### LEFT OUTER JOIN

Returns all students, including students without
matching attendance records.

### RIGHT OUTER JOIN

Returns all attendance records, including records
without matching student information.

### FULL OUTER JOIN

Returns matching and unmatched records from both tables.

### Additional Queries

- Enrollment joins
- Students without attendance
- Unmatched attendance records

## Query Optimization

Indexes are created on:

- Attendance student ID
- Attendance course ID
- Attendance date
- Enrollment student ID
- Enrollment course ID

SQLite EXPLAIN QUERY PLAN is used to inspect
the query execution strategy.

## Performance Monitoring

The application measures:

- Database generation time
- Individual SQL query execution time
- Total join execution time
- Records returned
- Records processed per second

Performance results are stored in:

    reports/sql_performance.json

Actual execution times depend on the system,
database size and available hardware.

## Testing

Run:

    python -m pytest tests/ -v

Tests cover:

- Database creation
- 50,000-record generation
- INNER JOIN
- LEFT OUTER JOIN
- RIGHT OUTER JOIN
- FULL OUTER JOIN
- Enrollment queries
- Missing attendance
- Unmatched attendance
- Empty tables
- Index creation
- Query performance
- Invalid query handling
- Parameterized SQL operations

## GitHub Actions

Automated tests run on every push and pull request
affecting the DAY_22_1 folder.

## Security Checks

- Uses parameterized SQL for data values.
- Avoids accepting arbitrary SQL query names.
- Uses a fixed list of table names for count queries.
- Does not require external database credentials.
- Uses synthetic student information.
- Does not expose real student records.

## Design Notes

The database uses relational tables to reduce
unnecessary data duplication.

Indexes improve lookup and join performance.

Batch insertion reduces memory consumption
when generating large attendance tables.

## Trade-offs

- SQLite is suitable for local testing but is not
  a replacement for a distributed production database.
- Indexes improve read performance but increase
  storage and insertion costs.
- FULL OUTER JOIN may return more rows than
  INNER JOIN because unmatched records are retained.
- Fetching complete query results into memory
  increases memory consumption.
- Synthetic datasets do not represent every
  real-world database distribution.

## Completion Criteria

- 50,000 attendance records generated.
- Relational database created.
- Four SQL join types executed.
- Unmatched records identified.
- Indexes created.
- Query execution times recorded.
- Performance report generated.
- Automated tests configured.
