
"""Streamlit Personal Finance Tracker dashboard."""

from pathlib import Path
import json

import streamlit as st
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns

from main import run_pipeline, ROOT, load_config
from src.validation import validate_finance_data
from src.statistical_analysis import calculate_skewness, run_anova

st.set_page_config(
    page_title="Personal Finance Tracker",
    layout="wide"
)

st.title("Personal Finance Tracker")
st.caption("Level 27 | Statistical Finance Analysis")

config = load_config()

csv_path = (
    ROOT / config["data_dir"] / config["dataset_file"]
)

if st.sidebar.button("Generate / Refresh Dataset"):

    with st.spinner("Processing 75,000 records..."):
        run_pipeline()

    st.success("Dataset generated successfully!")
    st.rerun()

if not csv_path.exists():

    st.info(
        "Generate the dataset using the sidebar button "
        "or run python main.py."
    )

    st.stop()

try:

    df = pd.read_csv(
        csv_path,
        parse_dates=["date"]
    )

    validate_finance_data(df)

except (OSError, ValueError, TypeError, pd.errors.ParserError) as exc:

    st.error(f"Dataset loading failed: {exc}")
    st.stop()


# Overview

st.subheader("Financial Overview")

c1, c2, c3 = st.columns(3)

c1.metric("Total Records", f"{len(df):,}")

c2.metric(
    "Average Income",
    f"₹{df['income'].mean():,.2f}"
)

c3.metric(
    "Average Expenses",
    f"₹{df['expenses'].mean():,.2f}"
)


# Scatter plots

st.subheader("Scatter Trends")

left, right = st.columns(2)

with left:

    st.scatter_chart(
        df,
        x="income",
        y="expenses",
        color="category"
    )

with right:

    st.scatter_chart(
        df,
        x="income",
        y="savings",
        color="category"
    )


# Category comparison

st.subheader("Category-wise Median Expenses")

st.bar_chart(
    df.groupby(
        "category",
        observed=True
    )["expenses"].median().sort_values()
)


# Skewness

st.subheader("Skewness Analysis")

skewness = calculate_skewness(df)

st.dataframe(
    skewness,
    use_container_width=True
)


# Boxplot

st.subheader("Expense Boxplots")

fig, ax = plt.subplots(figsize=(11, 5))

sns.boxplot(
    data=df.sample(
        min(10000, len(df)),
        random_state=42
    ),
    x="category",
    y="expenses",
    ax=ax
)

ax.tick_params(axis="x", rotation=20)

st.pyplot(fig)
plt.close(fig)


# ANOVA

st.subheader("ANOVA Verification")

anova = run_anova(
    df,
    config["significance_level"]
)

a, b, c = st.columns(3)

a.metric(
    "F-statistic",
    f"{anova['f_statistic']:.3f}"
)

b.metric(
    "P-value",
    f"{anova['p_value']:.6g}"
)

c.metric(
    "Significant",
    "Yes" if anova["significant"] else "No"
)

st.write(anova["conclusion"])

st.write(
    "Category mean expenses:",
    anova["group_means"]
)


# Performance

st.subheader("Performance Report")

performance_path = (
    ROOT / config["output_dir"] / config["performance_file"]
)

if performance_path.exists():

    st.json(
        json.loads(
            performance_path.read_text(encoding="utf-8")
        )
    )


# Download

st.download_button(
    "Download Finance Dataset",
    df.to_csv(index=False).encode("utf-8"),
    file_name="personal_finance_75000.csv",
    mime="text/csv"
)
