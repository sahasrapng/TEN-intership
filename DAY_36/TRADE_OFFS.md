# Trade-Offs Report – Level 36

## 1. MiniBatchKMeans
Advantage:
Faster clustering on large datasets.

Trade-off:
May produce slightly different clusters compared
with conventional K-Means.

## 2. Silhouette Sampling
Advantage:
Reduces the computational cost of silhouette analysis.

Trade-off:
The score is an estimate based on a sample rather
than the complete dataset.

## 3. StandardScaler
Advantage:
Prevents high-magnitude features from dominating
distance calculations.

Trade-off:
Sensitive to extreme outliers.

## 4. Cluster Range
Advantage:
Testing 2–8 clusters provides a manageable comparison.

Trade-off:
The best solution may require testing a wider range.

## 5. Synthetic Data
Advantage:
Allows repeatable large-scale testing without
exposing real customer information.

Trade-off:
Synthetic customer behaviour may not represent
real-world booking patterns.
