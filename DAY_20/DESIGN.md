# Design Notes - Level 20

## Architecture

The project follows a modular architecture.

1. data_generator.py generates synthetic customer records.
2. config.py stores configurable settings.
3. clustering.py performs feature engineering and clustering.
4. main.py controls execution and performance monitoring.
5. tests/ validates application behavior.

## Feature Engineering

Additional variables:

- Average spend per order.
- Spending per active day.

These variables provide additional customer behavior signals.

## Clustering Strategy

StandardScaler normalizes numerical features.

K-Means models are evaluated using silhouette scores.

The best scoring cluster count is selected.

MiniBatchKMeans is used for final segmentation
to improve scalability.

## Performance Optimization

- Sample-based silhouette evaluation.
- MiniBatchKMeans for full-data clustering.
- Vectorized Pandas and NumPy operations.
- Configurable batch size.
- Reduced repeated processing.

## Error Handling

Invalid inputs, missing columns, duplicate IDs,
non-finite values and invalid feature ranges
are checked before model training.

## Testing

Pytest covers data generation, validation,
feature engineering, cluster selection,
invalid inputs and output generation.
