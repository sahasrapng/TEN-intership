# E-commerce Product Catalogue – Level 16

## Overview

This project performs customer segmentation using K-Means
clustering on 20,000 synthetic e-commerce customer records.

Silhouette analysis is used to compare different cluster
sizes and identify an optimal number of customer groups.

## Features

- Generates 20,000 customer records.
- Validates customer data and input ranges.
- Scales numerical customer behaviour features.
- Tests cluster counts from 2 to 6.
- Uses silhouette scores to select the best cluster count.
- Generates silhouette plots and a PCA visualization.
- Summarizes customer profiles and cluster sizes.
- Measures execution time.
- Saves clustered data and a JSON report.

## Technologies

- Python
- Pandas
- NumPy
- Scikit-learn
- Matplotlib
- Pytest
- GitHub Actions

## Project Structure

See the DAY_16 directory.

## Installation

Install dependencies:

pip install -r requirements.txt

## Run

python run.py

## Run Tests

python -m pytest tests/ -v

## Outputs

- data/customer_segments.csv
- reports/clustering_report.json
- plots/silhouette_scores.png
- plots/cluster_silhouette.png
- plots/customer_segments_pca.png

## Evaluation

The silhouette score measures how well customers fit within
their assigned clusters compared with neighbouring clusters.

A higher score generally indicates better-separated clusters.
The selected cluster count is the one with the highest
measured silhouette score among the tested values.

## Performance

The program processes 20,000 records and records data
generation, clustering, plotting, and total execution time.

Actual timings are recorded in the JSON report.

## Security

- No credentials or API keys are stored in source code.
- Configuration is separated from application logic.
- Customer data is validated before clustering.
- Unsafe output paths are rejected.
- Synthetic data is used instead of real personal information.

## Limitations

- Synthetic customers may not represent actual shoppers.
- K-Means is sensitive to scaling and outliers.
- Silhouette scores do not guarantee commercially useful segments.
- The tested cluster range may not contain the true best grouping.
- PCA reduces dimensions for visualization and can lose information.

## Future Improvements

- Evaluate DBSCAN and hierarchical clustering.
- Use real anonymized purchase histories.
- Add cluster stability analysis.
- Compare alternative distance metrics.
- Build customer-specific marketing recommendations.
