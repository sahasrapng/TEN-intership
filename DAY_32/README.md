# Job Board Platform – Level 32

## Overview

A customer segmentation pipeline for a synthetic Job Board Platform.
It uses K-Means clustering and silhouette analysis to identify useful
customer groups from job-seeker activity and profile attributes.

The pipeline supports 100,000 records and records execution time
and memory usage.

## Features

- Synthetic customer data generation.
- Customer activity and profile validation.
- StandardScaler feature normalization.
- K-Means clustering.
- Silhouette score comparison across candidate cluster counts.
- Automatic selection of the highest-scoring candidate.
- Silhouette visualization.
- Cluster size and profile summaries.
- Runtime and memory monitoring.
- Automated tests and dependency security auditing.

## Installation

```bash
cd DAY_32_1
python -m pip install -r requirements.txt
