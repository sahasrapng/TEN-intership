# Event Ticket Booking – Customer Segmentation

## Level 36

### Objective
Segment 1,20,000 event ticket booking customers using MiniBatch K-Means clustering.

### Features
- Synthetic customer data generation.
- Customer behaviour analysis.
- Feature standardization using StandardScaler.
- MiniBatch K-Means clustering.
- Silhouette analysis for cluster selection.
- Optimal cluster identification.
- Customer segment summaries.
- Execution time and performance reporting.
- Automated testing and security auditing.

### Dataset
The system generates 1,20,000 customer records containing:
- Recency days
- Booking count
- Average tickets
- Average spending
- Weekend booking ratio
- Discount usage ratio
- Event diversity

### Installation

    pip install -r requirements.txt

### Run the project

    python main.py

### Run tests

    pytest -v

### Outputs

- data/customer_bookings.csv
- results/customer_segments.csv
- results/silhouette_scores.csv
- results/silhouette_analysis.png
- results/cluster_summary.csv
- reports/performance.json

### Silhouette analysis

The project compares cluster counts from 2 to 8.
The highest silhouette score identifies the best-scoring
cluster configuration among those tested.

Silhouette scores range from -1 to +1.
Higher scores generally indicate better-separated clusters.

### Performance

The performance report records:
- Number of records processed
- Data generation time
- Preprocessing time
- Clustering time
- Total execution time
- Optimal cluster count
- Best silhouette score
- Customer counts per cluster
