
# Personal Finance Tracker - Level 28

## Customer Segmentation Using Silhouette Analysis

This project segments 80,000 customer records using
MiniBatchKMeans clustering and silhouette analysis.

## Features

- Generates 80,000 customer records.
- Validates financial datasets.
- Standardizes numerical features.
- Tests cluster counts from 2 to 8.
- Uses silhouette scores to identify optimal clusters.
- Assigns all customers to their final clusters.
- Generates silhouette analysis plots.
- Measures execution time.
- Provides an interactive Streamlit dashboard.

## Project Structure

```text
DAY_28_1/
├── .github/workflows/level28.yml
├── src/
│   ├── __init__.py
│   ├── data_generator.py
│   ├── validation.py
│   ├── segmentation.py
│   └── pipeline.py
├── tests/
│   └── test_pipeline.py
├── data/
├── reports/
├── app.py
├── main.py
├── config.json
├── requirements.txt
├── .gitignore
└── README.md
```

## Installation

```bash
pip install -r requirements.txt
```

## Run the Project

```bash
python main.py
```

## Run Dashboard

```bash
streamlit run app.py
```

## Run Tests

```bash
python -m pytest tests/ -v
```

## Security Audit

```bash
pip-audit -r requirements.txt
```

## Outputs

The reports directory contains:

- customer_segments.csv
- silhouette_analysis.png
- runtime_metrics.json

## Methodology

1. Generate customer financial data.
2. Validate missing values, data types and ranges.
3. Standardize financial features.
4. Apply MiniBatchKMeans for different cluster counts.
5. Calculate silhouette scores using a reproducible sample.
6. Select the cluster count with the highest silhouette score.
7. Train the final clustering model on all 80,000 records.
8. Export customer segments and execution metrics.

## Performance

The application measures actual execution time
using Python's time.perf_counter().

Runtime depends on hardware and software versions.

## Testing and CI

GitHub Actions executes automated tests on every
push and pull request to the main branch.

Dependency vulnerabilities are checked using pip-audit.

## Design Decisions and Trade-offs

- MiniBatchKMeans reduces memory usage and training time.
- StandardScaler prevents monetary features from dominating.
- Sampled silhouette analysis reduces computational cost.
- Synthetic data provides reproducibility.
- Sampled scores approximate, rather than equal, full-dataset scores.

## Edge Cases

The application checks:

- Missing columns.
- Empty datasets.
- Duplicate customer IDs.
- Missing and infinite values.
- Invalid numerical values.
- Negative financial amounts.
- Invalid ratio ranges.
- Invalid cluster configurations.

## Security

- No credentials embedded in source code.
- Generated data and reports excluded from Git.
- Dependencies checked using pip-audit.
- Real financial data should be anonymized.
- Exported customer records should have restricted access.

## Limitations

Customer clusters represent financial behaviour patterns.
They should not independently determine credit eligibility
or other consequential financial decisions.
