
# Design Notes – Level 27

## Architecture

1. data_generator.py
   Generates reproducible synthetic financial records.

2. validation.py
   Checks data quality and input constraints.

3. statistical_analysis.py
   Performs scatter plotting, boxplots,
   skewness and ANOVA.

4. performance.py
   Tracks execution time and memory usage.

5. main.py
   Executes the complete pipeline.

6. app.py
   Displays the Streamlit dashboard.

## Statistical Design

Lognormal expense variation is used to
create right-skewed distributions.

One-way ANOVA compares mean expenses
across five categories.

## Performance Design

75,000 records are generated and analysed.

Plots use a maximum sample of 10,000 rows
to improve rendering speed.

ANOVA and skewness use all records.

## Trade-offs

- Synthetic data protects real financial privacy.
- CSV is portable but less compact than Parquet.
- ANOVA tests overall group differences.
- Pairwise post-hoc testing is not included.
- Statistical significance does not necessarily
  imply practical financial importance.
