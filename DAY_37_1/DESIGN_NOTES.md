# Design Notes – Level 37

## Architecture

The project separates configuration validation, data generation,
web scraping, recommendation logic, and pipeline execution.

## Data generation

NumPy generates reproducible movie metadata using a configurable
random seed. Pandas stores and exports the dataset.

## Web scraping

BeautifulSoup parses structural HTML tables rather than relying on
fragile positional text extraction. Requests handles HTTP retrieval
with a configurable timeout and user-agent.

Scraping is disabled by default so the normal pipeline and CI tests
do not depend on external websites. Enable it through config.json.

## Recommendation model

TF-IDF converts movie genres and overviews into sparse feature vectors.
NearestNeighbors uses cosine distance to identify similar movies.

## Validation and error handling

- Configuration keys and data types are checked.
- Invalid URLs and empty HTML are rejected.
- HTTP errors and request timeouts produce clear exceptions.
- Missing movie fields and invalid recommendation requests are rejected.
- Output directories are created automatically.

## Performance measurement

The pipeline records data generation, model training, recommendation,
optional scraping, and total execution time.

## Testing strategy

Unit tests use small deterministic datasets and local HTML fixtures.
The GitHub Actions workflow also executes the complete 125,000-record
pipeline.
