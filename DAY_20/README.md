
# Food Delivery Tracker - Level 20

## Project Overview
A machine learning project that segments food delivery customers
using K-Means clustering and silhouette analysis.

## Objectives
- Process 40,000 customer records.
- Identify customer purchasing patterns.
- Determine optimal cluster count.
- Generate silhouette visualizations.
- Produce customer segmentation reports.
- Measure execution time.

## Technologies
- Python 3.11
- Pandas
- NumPy
- Scikit-learn
- Matplotlib
- Seaborn
- Pytest

## Installation

    pip install -r requirements.txt

## Run Project

    python main.py

## Run Tests

    python -m pytest tests/ -v

## Generated Outputs

The output folder contains:

- customer_segments.csv
- cluster_summary.csv
- silhouette_scores.csv
- silhouette_plot.png
- cluster_comparison.png
- customer_clusters.png
- performance.txt

## Dataset

The project generates 40,000 synthetic customer records
if an input dataset does not already exist.

An existing dataset can be supplied through config.py.

## Performance

Execution time is measured automatically using
time.perf_counter().

The actual processing time is recorded in performance.txt.

## Security

- No credentials or API keys.
- No unsafe dynamic code execution.
- Input validation before processing.
- Controlled output directory.
- No unnecessary customer personal information.

## Limitations

Silhouette analysis uses a representative sample
to reduce computational expense.

The final MiniBatch K-Means model processes all records.

## Future Improvements

- Compare DBSCAN and hierarchical clustering.
- Add interactive customer dashboards.
- Test cluster stability.
- Use real anonymized delivery datasets.
- Add automated model monitoring.
