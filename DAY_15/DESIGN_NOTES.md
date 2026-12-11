# Design Notes – Level 15

1. Pandas provides efficient tabular data processing.
2. NumPy generates reproducible synthetic records.
3. Matplotlib creates statistical visualizations.
4. SciPy performs skewness and ANOVA calculations.
5. JSON configuration separates settings from application logic.
6. Pytest validates functionality and edge cases.

# Trade-offs

- Synthetic data improves reproducibility but lacks
  real-world complexity.
- Scatter plots reveal relationships but do not
  establish causation.
- Boxplots identify potential outliers but cannot
  automatically determine whether they are errors.
- ANOVA identifies group differences but does not
  identify which groups differ.
- Statistical significance does not necessarily
  indicate practical importance.

# Future Improvements

- Welch ANOVA and Games-Howell comparisons.
- Effect-size calculations.
- Interactive Plotly dashboards.
- Real-world catalogue integration.
- Larger-scale performance optimization.
