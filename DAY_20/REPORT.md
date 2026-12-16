
# Level 20 - Trade-offs and Performance Report

## Objective

Segment 40,000 food delivery customers using
K-Means clustering and silhouette analysis.

## Performance

Target dataset: 40,000 records.

Execution time: Automatically measured and saved
in output/performance.txt.

Memory usage: Depends on available system RAM.

## Trade-offs

1. K-Means is efficient but assumes relatively
   compact clusters.

2. StandardScaler prevents large numerical values
   from dominating distance calculations.

3. Silhouette analysis on a sample reduces
   computation time but may not perfectly represent
   the entire dataset.

4. MiniBatchKMeans improves scalability but can
   produce slightly different cluster assignments
   compared with standard K-Means.

## Limitations

- Synthetic data may not represent actual customers.
- Cluster selection depends on the sampled records.
- Customer behavior can change over time.
- Silhouette scores alone cannot determine
  business usefulness.

## Future Improvements

- Validate segments using real delivery data.
- Compare multiple clustering algorithms.
- Add cluster stability measurements.
- Build an interactive analytics dashboard.
- Monitor changing customer behavior.

## Conclusion

The project demonstrates scalable customer
segmentation using 40,000 records, automated
cluster selection, silhouette visualization,
testing and execution-time monitoring.
