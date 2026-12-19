# Level 24 Design Notes

1. Student-level aggregation is used instead of daily-row clustering.
2. StandardScaler standardizes numerical features.
3. Student IDs and departments are excluded from model training.
4. K-Means evaluates cluster counts from 2 to 8.
5. Silhouette score selects the best cluster count.
6. Silhouette calculations use a maximum sample of 10,000 students.
7. K-Means fits all student observations.
8. Random state 42 ensures reproducibility.
9. Runtime is measured using time.perf_counter().
10. Cluster profiles help interpret the resulting groups.

## Trade-offs

- K-Means is computationally efficient.
- Outliers can influence cluster centres.
- Silhouette scores do not guarantee meaningful educational categories.
- Synthetic data cannot establish real-world student behaviour.
- Cluster labels require interpretation before operational use.
