
import json
from pathlib import Path

import pandas as pd
import plotly.express as px
import streamlit as st

from src.data_generator import generate_dirty_transactions
from src.data_cleaner import (
    DataCleaningError,
    inspect_dataset,
    clean_transactions,
    calculate_standard_deviation
)


BASE_DIR = Path(__file__).resolve().parent

with (BASE_DIR / "config.json").open(
    "r", encoding="utf-8"
) as file:
    CONFIG = json.load(file)


st.set_page_config(
    page_title="Personal Finance Tracker",
    page_icon="💰",
    layout="wide"
)

st.title("Personal Finance Tracker")
st.caption("Level 26 | Dirty Data Cleaning and Statistical Analysis")


@st.cache_data
def load_data():
    return generate_dirty_transactions(
        records=CONFIG["records"],
        seed=CONFIG["random_seed"]
    )


dirty_df = load_data()

st.subheader("Original Dataset")

col1, col2, col3 = st.columns(3)

col1.metric("Total Records", f"{len(dirty_df):,}")

col2.metric(
    "Missing Values",
    f"{int(dirty_df.isna().sum().sum()):,}"
)

col3.metric(
    "Duplicate Rows",
    f"{int(dirty_df.duplicated().sum()):,}"
)

st.dataframe(
    dirty_df.head(100),
    use_container_width=True
)


# Dataset examination
st.subheader("Data Quality Examination")

inspection = inspect_dataset(dirty_df)

quality_df = pd.DataFrame({
    "Column": list(inspection["missing_values"].keys()),
    "Missing Values": list(inspection["missing_values"].values())
})

fig = px.bar(
    quality_df,
    x="Column",
    y="Missing Values",
    title="Missing Values by Column"
)

st.plotly_chart(fig, use_container_width=True)

st.write("Dataset inspection report")
st.json(inspection)


# Standard deviation before cleaning
st.subheader("Standard Deviation Before Cleaning")

before_stats = calculate_standard_deviation(dirty_df)

st.json(before_stats)


# Cleaning controls
st.subheader("Clean Dataset")

method = st.selectbox(
    "Choose missing-value filling strategy",
    ["ffill_bfill", "ffill", "bfill"],
    help="Filling is performed chronologically within each account."
)

threshold = st.slider(
    "Outlier detection threshold",
    min_value=1.0,
    max_value=5.0,
    value=float(CONFIG["outlier_std_threshold"]),
    step=0.5
)


if st.button("Clean Transactions", type="primary"):

    try:
        cleaned_df, report = clean_transactions(
            dirty_df,
            fill_method=method,
            threshold=threshold
        )

        st.success("Dataset cleaned successfully.")

        # Results
        st.subheader("Cleaning Results")

        col1, col2, col3 = st.columns(3)

        col1.metric(
            "Cleaned Records",
            f"{len(cleaned_df):,}"
        )

        col2.metric(
            "Rows Removed",
            f"{report['rows_removed']:,}"
        )

        col3.metric(
            "Processing Time",
            f"{report['processing_time_seconds']} sec"
        )

        st.write(
            f"Processing speed: "
            f"{report['records_per_second']:,.2f} records/second"
        )

        # Standard deviation comparison
        st.subheader("Standard Deviation Comparison")

        comparison = []

        for column in ["amount", "balance"]:

            comparison.append({
                "Column": column,
                "Before": report["standard_deviation_before"][column][
                    "standard_deviation"
                ],
                "After": report["standard_deviation_after"][column][
                    "standard_deviation"
                ]
            })

        comparison_df = pd.DataFrame(comparison)

        st.dataframe(
            comparison_df,
            use_container_width=True
        )

        fig = px.bar(
            comparison_df,
            x="Column",
            y=["Before", "After"],
            barmode="group",
            title="Standard Deviation Before vs After Cleaning"
        )

        st.plotly_chart(fig, use_container_width=True)

        # Outlier analysis
        st.subheader("Outlier Analysis")

        st.metric(
            "Outliers Identified",
            f"{report['outliers_detected']:,}"
        )

        st.caption(
            "Outliers are flagged for review, not automatically deleted."
        )

        # Cleaned dataset
        st.subheader("Cleaned Transaction Dataset")

        st.dataframe(
            cleaned_df.head(100),
            use_container_width=True
        )

        # Downloads
        st.download_button(
            label="Download Cleaned CSV",
            data=cleaned_df.to_csv(index=False).encode("utf-8"),
            file_name="cleaned_transactions.csv",
            mime="text/csv"
        )

        st.download_button(
            label="Download Cleaning Report",
            data=json.dumps(
                report,
                indent=4,
                allow_nan=False
            ),
            file_name="cleaning_report.json",
            mime="application/json"
        )

    except (ValueError, RuntimeError, DataCleaningError) as exc:
        st.error(f"Cleaning failed: {exc}")

    except Exception as exc:
        st.error(f"Unexpected error: {exc}")
