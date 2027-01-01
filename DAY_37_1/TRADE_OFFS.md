# Trade-offs Report – Level 37

## 1. Synthetic dataset

Advantage:
- Reproducible and suitable for testing at 125,000 records.
- Does not depend on external movie databases.

Trade-off:
- Generated records are not real movie catalogue data.

## 2. BeautifulSoup table extraction

Advantage:
- Extracts structured HTML tables into reusable DataFrames.
- Supports different public pages without hardcoding one table layout.

Trade-off:
- Pages rendered entirely through JavaScript may not expose tables
  in the downloaded HTML.
- Website layout changes can affect extraction.

## 3. TF-IDF recommendation model

Advantage:
- Interpretable content-based recommendations.
- Does not require user ratings or a trained deep-learning model.

Trade-off:
- Recommendations depend on the quality of movie descriptions
  and genre labels.
- It does not learn collaborative user preferences.

## 4. Nearest-neighbour search

Advantage:
- Straightforward similarity-based retrieval.
- Uses sparse TF-IDF vectors.

Trade-off:
- Brute-force neighbour search can become slower as the dataset grows.
- Larger production datasets may require approximate nearest-neighbour
  indexing or a dedicated vector database.

## 5. Optional scraping

Advantage:
- CI remains reproducible without depending on external websites.

Trade-off:
- Public tables are not refreshed unless scraping is enabled.

## 6. Performance

Runtime measurements are recorded locally in reports/performance.json.
Execution time varies by CPU, memory, network, and dependency versions.
