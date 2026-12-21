
"""Personal Finance Tracker Streamlit dashboard."""

import json
from pathlib import Path

import pandas as pd
import plotly.express as px
import streamlit as st

from src.data_generator import generate_transactions

from src.finance_tracker import (
    FinanceDataError,
    load_config,
    validate_transactions,
    category_summary,
    financial_summary,
    monthly_summary,
    detect_anomalies,
    run_benchmark
)


ROOT = Path(__file__).resolve().parent

st.set_page_config(
    page_title="Personal Finance Tracker",
    page_icon="💰",
    layout="wide"
)

st.title("💰 Personal Finance Tracker")

st.caption(
    "Track income, expenses, savings and unusual transactions."
)


# Configuration

try:

    config = load_config(ROOT / "config.json")

except FinanceDataError as error:

    st.error(str(error))
    st.stop()


DATA_PATH = ROOT / config["data_file"]

DATA_PATH.parent.mkdir(
    parents=True,
    exist_ok=True
)


# Data loading

@st.cache_data
def load_demo_data():

    if not DATA_PATH.exists():

        data = generate_transactions(
            config["records"],
            config["random_seed"]
        )

        data.to_csv(DATA_PATH, index=False)

    from src.finance_tracker import load_transactions

    return load_transactions(DATA_PATH)


st.sidebar.header("Data management")

uploaded_file = st.sidebar.file_uploader(
    "Upload transaction CSV",
    type=["csv"]
)

if uploaded_file is not None:

    max_bytes = (
        config.get("max_upload_mb", 25)
        * 1024
        * 1024
    )

    if uploaded_file.size > max_bytes:

        st.error("Uploaded file exceeds the size limit.")
        st.stop()

    try:

        uploaded_file.seek(0)

        uploaded_data = pd.read_csv(uploaded_file)

        df = validate_transactions(uploaded_data)

    except (
        FinanceDataError,
        pd.errors.ParserError,
        pd.errors.EmptyDataError,
        UnicodeDecodeError,
        ValueError
    ) as error:

        st.error(f"Invalid uploaded file: {error}")
        st.stop()

else:

    try:

        df = load_demo_data()

    except FinanceDataError as error:

        st.error(str(error))
        st.stop()


if st.sidebar.button("Reset demo dataset"):

    demo = generate_transactions(
        config["records"],
        config["random_seed"]
    )

    demo.to_csv(DATA_PATH, index=False)

    load_demo_data.clear()

    st.rerun()


# Financial summary

summary = financial_summary(df)

currency = config.get(
    "currency_symbol",
    "₹"
)

st.caption(
    f"Analysing {len(df):,} validated transactions"
)

col1, col2, col3, col4 = st.columns(4)

col1.metric(
    "Total Income",
    f"{currency}{summary['total_income']:,.2f}"
)

col2.metric(
    "Total Expenses",
    f"{currency}{summary['total_expenses']:,.2f}"
)

col3.metric(
    "Balance",
    f"{currency}{summary['balance']:,.2f}"
)

col4.metric(
    "Savings Rate",
    f"{summary['savings_rate']:.2f}%"
)


# Monthly financial trends

st.divider()

st.subheader("Monthly Financial Overview")

monthly = monthly_summary(df)

if not monthly.empty:

    monthly_chart = monthly.melt(
        id_vars="month",
        value_vars=["income", "expense"],
        var_name="transaction_type",
        value_name="amount"
    )

    fig = px.line(
        monthly_chart,
        x="month",
        y="amount",
        color="transaction_type",
        markers=True,
        title="Monthly Income vs Expenses"
    )

    st.plotly_chart(
        fig,
        use_container_width=True
    )


# Category analysis

st.divider()

st.subheader("Expense Category Analysis")

categories = category_summary(df)

col1, col2 = st.columns(2)

with col1:

    if not categories.empty:

        fig = px.pie(
            categories,
            names="category",
            values="amount",
            hole=0.45,
            title="Expense Distribution"
        )

        st.plotly_chart(
            fig,
            use_container_width=True
        )

with col2:

    if not categories.empty:

        fig = px.bar(
            categories,
            x="category",
            y="amount",
            title="Category-wise Spending"
        )

        st.plotly_chart(
            fig,
            use_container_width=True
        )


# Transaction filters

st.divider()

st.subheader("Transaction History")

type_filter = st.multiselect(
    "Transaction type",
    ["income", "expense"],
    default=["income", "expense"]
)

category_filter = st.multiselect(
    "Select categories",
    sorted(df["category"].unique())
)

filtered = df[
    df["transaction_type"].isin(type_filter)
]

if category_filter:

    filtered = filtered[
        filtered["category"].isin(category_filter)
    ]

st.write(
    f"Showing {len(filtered):,} transactions"
)

st.dataframe(
    filtered.sort_values(
        "date",
        ascending=False
    ),
    use_container_width=True,
    hide_index=True
)

st.download_button(
    "Download filtered transactions",
    data=filtered.to_csv(index=False).encode("utf-8"),
    file_name="filtered_transactions.csv",
    mime="text/csv"
)


# Anomaly detection

st.divider()

st.subheader("Unusual Transaction Detection")

st.caption(
    "Uses SciPy Z-scores and Scikit-learn Isolation Forest."
)

if st.button("Detect unusual transactions"):

    with st.spinner("Analysing transactions..."):

        anomalies = detect_anomalies(
            df,
            config["anomaly_contamination"]
        )

    st.write(
        f"Found {len(anomalies):,} unusual transactions."
    )

    st.warning(
        "Anomaly flags are indicators for manual review, "
        "not proof of fraud."
    )

    st.dataframe(
        anomalies,
        use_container_width=True,
        hide_index=True
    )


# Performance benchmarking

st.divider()

st.subheader("Performance Benchmark")

if st.button("Benchmark current dataset"):

    with st.spinner("Measuring execution time..."):

        report = run_benchmark(
            df,
            config["anomaly_contamination"]
        )

    reports_dir = ROOT / "reports"

    reports_dir.mkdir(
        parents=True,
        exist_ok=True
    )

    report_path = reports_dir / "performance.json"

    report_path.write_text(
        json.dumps(report, indent=4),
        encoding="utf-8"
    )

    st.success("Benchmark completed.")

    col1, col2, col3 = st.columns(3)

    col1.metric(
        "Records processed",
        f"{report['records_processed']:,}"
    )

    col2.metric(
        "Total execution time",
        f"{report['total_seconds']} sec"
    )

    col3.metric(
        "Unusual transactions",
        f"{report['anomalies_found']:,}"
    )

    st.json(report)

    st.download_button(
        "Download performance report",
        data=json.dumps(report, indent=4),
        file_name="performance.json",
        mime="application/json"
    )


st.divider()

st.caption(
    "Personal Finance Tracker | Level 25 | "
    "Synthetic data demonstration. Not financial or tax advice."
)
