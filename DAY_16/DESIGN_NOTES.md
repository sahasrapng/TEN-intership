# Design Notes – Level 16

## Objective

Segment 20,000 synthetic e-commerce customers using K-Means
and silhouette analysis.

## Methodology

1. Generate synthetic customer purchase behaviour.
2. Validate data types, missing values, and allowed ranges.
3. Select numerical customer behaviour features.
4. Standardize the features using StandardScaler.
5. Train K-Means models for cluster counts 2 through 6.
6. Calculate silhouette scores for each candidate.
7. Select the cluster count with the highest score.
8. Assign customers to the selected clusters.
9. Generate silhouette and PCA plots.
10. Record execution time and export results.

## Silhouette Analysis

A silhouette score ranges from -1 to 1.

- Near 1: customers are well matched to their clusters.
- Near 0: clusters overlap.
- Below 0: some customers may be assigned to unsuitable clusters.

## Trade-offs

- K-Means is efficient but assumes roughly spherical clusters.
- StandardScaler prevents large-scale features dominating distance.
- Sampling silhouette calculations reduces runtime but introduces
  some variation in the measured score.
- Testing more cluster counts can reveal better groupings but
  increases processing time.
- PCA makes visualization easier but loses some information.
- Synthetic data provides repeatability but may not reflect
  actual customer behaviour.

## Limitations

- The dataset is synthetic.
- Cluster labels do not automatically explain customer intent.
- Silhouette score alone does not establish business value.
- K-Means may be sensitive to outliers and initialization.

## Future Improvements

- Compare K-Means with DBSCAN and hierarchical clustering.
- Evaluate cluster stability across random seeds.
- Add real-world anonymized customer data.
- Study cluster profitability and retention.
- Test additional cluster counts.

## Security

- No hardcoded secrets.
- Configuration is stored separately.
- Input data is validated.
- Output directory traversal is rejected.
- No real customer personal data is required.
