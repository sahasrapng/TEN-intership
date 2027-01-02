# Movie Recommendation App – Level 38

## Overview

A Python-based movie data preparation project that generates and cleans
130,000 movie records. It examines missing values, duplicate records,
numeric outliers, and standard deviation before applying missing-value
imputation.

## Level 38 features

- Generates 130,000 synthetic movie records.
- Introduces missing values, inconsistent text, outliers, and duplicates.
- Inspects dirty data and calculates numeric standard deviations.
- Removes exact duplicate rows.
- Standardizes text columns.
- Detects and corrects invalid numeric values.
- Supports forward-fill, backward-fill, and combined imputation.
- Records execution timings.
- Exports dirty and cleaned CSV datasets and a JSON report.

## Project structure

See the project folder structure in the repository.

## Requirements

- Python 3.11+
- pandas
- numpy
- pytest

## Installation

```bash
python -m pip install -r requirements.txt
