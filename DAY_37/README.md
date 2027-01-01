# Movie Recommendation App – Level 37

## Overview
A content-based Movie Recommendation App that analyzes movie genres,
descriptions, and user ratings to recommend similar movies.

## Features
- Generates 5,000 synthetic movies.
- Processes 125,000 movie-rating records.
- Uses TF-IDF for movie metadata.
- Uses cosine similarity to identify similar movies.
- Combines similarity with rating popularity.
- Provides an interactive Streamlit interface.
- Displays popular movies and dataset statistics.
- Records generation, model-building, recommendation, and total execution time.
- Includes input validation and automated tests.

## Project Structure
- `config.json`: External project settings.
- `src/data_generator.py`: Synthetic movie and rating generation.
- `src/validation.py`: Configuration validation.
- `src/recommender.py`: Recommendation algorithm.
- `main.py`: Complete pipeline and performance report.
- `app.py`: Streamlit interface.
- `tests/`: Automated test suite.

## Environment Setup
Install the dependencies:

    pip install -r requirements.txt

## Run the Complete Pipeline
From the DAY_37 directory:

    python main.py

This generates the datasets, builds the recommendation model,
tests a sample recommendation, and saves timing results.

## Launch the App

    streamlit run app.py

Open the local Streamlit URL displayed in the terminal.

## Run Tests

    pytest -v

## Performance Report
The pipeline creates:

    reports/performance.json

It records:
- Number of rating records processed.
- Number of movies processed.
- Dataset generation time.
- Model-building time.
- Recommendation time.
- Total execution time.

Actual timings depend on the machine and environment.

## Security
Dependencies are checked using pip-audit in GitHub Actions.
The workflow temporarily excludes CVE-2026-137940 if it is reported
for Pillow; this is an exception, not a vulnerability fix.
Review the advisory and remove the exception when a verified fix
is available.

## Configuration
Change record counts, random seed, date range, and output paths
in config.json without modifying application code.

## One-Command Pipeline
After installing dependencies, run:

    python main.py
