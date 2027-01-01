# Design Notes – Level 36

## 1. Data Generation
Synthetic customer booking data is generated using NumPy
with a fixed random seed for reproducibility.

## 2. Preprocessing
StandardScaler standardizes the customer features so that
large spending values do not dominate distance calculations.

## 3. Clustering
MiniBatchKMeans is used instead of conventional K-Means
to reduce computation time on 1,20,000 records.

## 4. Optimal Cluster Selection
Cluster counts from 2 through 8 are evaluated using
silhouette scores.

## 5. Silhouette Sampling
Silhouette analysis uses a configurable random sample
of up to 5,000 customers to reduce memory and runtime.

## 6. Reproducibility
Random seeds are configured externally in config.json.

## 7. Error Handling
Input validation checks missing columns, invalid
configuration, missing values, and non-finite values.

## 8. Performance
Generation, preprocessing, clustering, and total
execution times are recorded.

## 9. Testing
Pytest verifies data generation, validation,
preprocessing, and clustering behaviour.
