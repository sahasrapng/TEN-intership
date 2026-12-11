# Design Notes – Level 16

## Objective

Build an interactive Streamlit dashboard for historical
e-commerce sales analysis using 20,000 transaction records.

## Design

1. Generate synthetic transaction data.
2. Validate required columns and data types.
3. Calculate transaction revenue.
4. Aggregate monthly sales.
5. Display interactive charts using Plotly.
6. Allow date, category, and region filtering.
7. Support CSV uploads.
8. Export filtered data.
9. Measure processing time.

## Visualizations

- Line chart: monthly revenue trend.
- Bar chart: revenue by category.
- Pie chart: revenue by region.
- Horizontal bar chart: top-selling products.

## Trade-offs

- Streamlit provides quick dashboard development but offers
  less frontend customization than a custom web application.
- Plotly supports interactive charts but can consume additional
  browser memory for large datasets.
- Pandas provides straightforward data processing but may become
  memory-intensive as records grow.
- Synthetic records make testing repeatable but do not represent
  real customer purchasing behaviour.
- CSV uploads are simple but are less scalable than database
  connections.
- Caching improves response time but cached data must be refreshed
  when the underlying source changes.

## Error Handling

- Reject empty datasets.
- Reject missing columns.
- Reject duplicate transaction identifiers.
- Validate dates, numeric values, discounts, and revenue.
- Handle invalid date selections.
- Handle empty filter results.
- Limit uploaded CSV file size.

## Security

- No hardcoded secrets.
- No credentials required for the sample dashboard.
- Validate uploaded data before visualization.
- Restrict accepted upload type to CSV.
- Check configured output paths.
- Avoid executing uploaded content.

## Performance

The application processes 20,000 records.
The runner records generation, validation, summary,
and total execution time.

## Limitations

- Synthetic sales data is not actual business data.
- No user authentication is implemented.
- No live database integration is included.
- Large uploads may increase memory consumption.
- The dashboard is descriptive, not predictive.

## Future Improvements

- Add database integration.
- Add login and access permissions.
- Add forecasting and anomaly detection.
- Add product profitability metrics.
- Add automated scheduled data refresh.
