# Trade-Offs Report – Level 36

## 1. Streamlit
Advantage:
Quick development and interactive dashboards.

Trade-off:
Less control over frontend layout than a custom web application.

## 2. Plotly
Advantage:
Interactive charts with zoom, hover, and filtering.

Trade-off:
Large charts may require additional browser resources.

## 3. Synthetic Data
Advantage:
Repeatable testing with 1,20,000 records.

Trade-off:
Synthetic revenue trends do not represent actual customers.

## 4. Pandas
Advantage:
Simple and effective group-based sales analysis.

Trade-off:
Large datasets consume memory during processing.

## 5. CSV Storage
Advantage:
Portable and easy to inspect.

Trade-off:
Less efficient than a database for concurrent users.

## 6. Cached Dashboard Data
Advantage:
Avoids reloading the full dataset on every interaction.

Trade-off:
Updated source files require a cache refresh.
