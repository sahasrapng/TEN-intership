
# Level 20 - Historical Sales Analysis Report

## Objective

Develop an interactive Streamlit dashboard for
historical food delivery sales analysis.

## Dataset

Target dataset: 40,000 transaction records.

Data contains:
- Order dates
- Cities
- Products
- Categories
- Quantities
- Prices
- Discounts
- Delivery times
- Payment methods
- Order statuses

## Performance

The benchmark measures:

1. Data generation time.
2. Data validation and preparation time.
3. KPI calculation time.
4. Total execution time.

Actual measurements are saved in:

output/performance.txt

Performance varies depending on hardware and
available memory.

## Trade-offs

### Advantages

- Streamlit enables quick dashboard development.
- Plotly provides interactive charts.
- Pandas supports efficient aggregation.
- Caching reduces repeated data processing.
- CSV export allows further analysis.

### Limitations

- CSV files are less suitable than databases
  for continuously growing transaction systems.
- Synthetic data does not guarantee realistic trends.
- Large transaction tables may affect browser rendering.
- Dashboard processing time excludes some browser
  rendering and network overhead.

## Security Review

- No credentials stored in source code.
- CSV upload restricted to CSV files.
- Upload size limited.
- Input validation performed.
- No eval or exec usage.
- No unnecessary customer personal information.
- Uploaded files are processed in memory.

## Future Improvements

- Integrate PostgreSQL.
- Add revenue forecasting.
- Add customer retention analysis.
- Implement role-based access.
- Add downloadable PDF reports.
- Deploy using Streamlit Community Cloud.

## Conclusion

The project provides an interactive historical
sales analytics dashboard designed for 40,000 records,
with automated testing, data validation,
performance benchmarking and visual reporting.
