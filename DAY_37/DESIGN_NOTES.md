# Design Notes – Level 37

## Architecture
The application uses separate modules for configuration validation,
synthetic data generation, recommendation logic, and user interface.

## Dataset
- 125,000 rating records.
- 5,000 movies.
- 20,000 possible users.
- Configurable random seed and date range.

## Recommendation Approach
1. Combine movie genres and overview text.
2. Convert metadata into TF-IDF vectors.
3. Calculate cosine similarity between movies.
4. Calculate average ratings and rating counts.
5. Combine similarity and normalized popularity scores.
6. Return the highest-scoring movies.

## Input Validation
- Check required configuration keys.
- Validate positive record and user counts.
- Validate date ranges and output paths.
- Check movie and rating schemas.
- Reject missing values, invalid ratings, duplicate movie IDs,
  and ratings referencing unknown movies.

## Error Handling
Invalid configuration, missing files, unknown movie titles,
and invalid recommendation counts produce clear errors.

## Performance
The pipeline uses NumPy arrays and pandas operations for data
generation and aggregation. TF-IDF produces a sparse matrix to
avoid storing a dense movie-feature matrix.

Execution timings are saved in reports/performance.json.

## Testing
Pytest covers configuration, generation, data validation,
recommendation output, and edge cases.

## Reproducibility
The random seed is stored in config.json.
