# Hospital Appointment Customer Segmentation – Day 12
## Project Overview
A machine learning project that segments hospital patients based on their appointment behaviour using K-Means clustering.

## Objectives
- Generate synthetic hospital appointment data.
- Validate and preprocess input data.
- Scale numerical features.
- Group patients into meaningful clusters.
- Use silhouette scores and plots to identify optimal cluster sizing.
- Compare clustering quality across different group counts.
- Measure execution time.
- Perform security checks.

## Technologies
- Python
- Pandas
- NumPy
- Scikit-learn
- Matplotlib
- Seaborn
- Pytest

## Design Notes
K-Means clustering will group patients based on appointment frequency, waiting time, consultation duration and missed appointments.

Silhouette analysis will help evaluate how well-separated the clusters are.

## Security
- Check for hardcoded secrets.
- Validate inputs.
- Avoid unsafe code execution.
- Check file permissions.

## Production Readiness
- External configuration
- Automated tests
- GitHub Actions workflow
- Error handling
- One-command execution
- Runtime measurement

## Final Report
The project will document clustering trade-offs, limitations and possible future improvements.
