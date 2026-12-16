
# Design Notes

## Architecture

The project uses a modular architecture.

- config.py: application settings.
- data_generator.py: synthetic transaction generation.
- sales_analysis.py: validation and analytics.
- app.py: Streamlit dashboard.
- tests/: automated testing.

## Dashboard Design

The dashboard contains:

1. Sales overview KPIs.
2. Daily and monthly revenue trends.
3. Category performance.
4. City-wise sales.
5. Top-selling products.
6. Historical transaction table.

## Data Processing

Pandas handles filtering and aggregation.

NumPy performs numerical calculations.

Plotly renders interactive visualizations.

## Performance Optimization

- Streamlit data caching.
- Vectorized Pandas operations.
- Grouped aggregations.
- Configurable record generation.
- Avoid unnecessary repeated calculations.

## Error Handling

Invalid CSV uploads, missing columns, duplicate
IDs, invalid dates and numerical errors are handled
before dashboard analysis.

## Testing

Pytest validates generation, data quality,
KPI calculations, historical summaries and edge cases.
