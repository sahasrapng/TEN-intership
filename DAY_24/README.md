# Student Attendance Portal – Level 24

## Project Overview

This project implements student behavioural segmentation using K-Means clustering and silhouette analysis.

The objective is to identify groups of students based on their attendance patterns and determine the optimal number of clusters.

## Dataset

- Total records: 60,000
- Students: 600
- Attendance days: 100
- Attendance statuses: Present, Late, Absent, Leave

## Features

1. Attendance rate
2. Absence rate
3. Late rate
4. Leave rate
5. Recent attendance rate
6. Recent absence rate
7. Attendance consistency
8. Longest absence streak

## Machine Learning

- Algorithm: K-Means
- Scaling: StandardScaler
- Evaluation: Silhouette Score
- Cluster range: 2–8
- Optimal cluster selection: Highest silhouette score

## Visualizations

- Silhouette score comparison
- Detailed silhouette plot
- Cluster behaviour comparison

## Execution

Install dependencies:

`pip install -r requirements.txt`

Run the complete project:

`python main.py`

Run tests:

`python -m pytest tests/ -v`

## Performance Monitoring

The application measures:
- Data generation time
- Feature engineering and clustering time
- Visualization and reporting time
- Total execution time

Results are stored in `reports/clustering_metrics.json`.

## Testing and CI

GitHub Actions automatically runs the test suite and 60,000-record benchmark on every push to main and every pull request targeting main.

## Security

- Synthetic data only
- No hardcoded credentials
- Input validation
- No unsafe dynamic execution
- Controlled local file outputs

## Trade-offs

K-Means is efficient and interpretable but assumes relatively compact, distance-based clusters.

Silhouette analysis helps identify suitable group sizes, but cluster quality must also be evaluated using student behaviour profiles.

Student segmentation should support early intervention rather than automated disciplinary decisions.
