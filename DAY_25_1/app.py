
"""Interactive Personal Finance Tracker dashboard."""

import json
from pathlib import Path

import pandas as pd
import plotly.express as px
import streamlit as st

from src.data_generator import generate_transactions
from src.finance_tracker import (
    category_summary,
    detect_anomalies,
    financial_summary,
    monthly_summary,
    validate_transactions,
)


BASE_DIR = Path(__file__).resolve().parent

with (BASE_DIR / "config.json").open("r", encoding="utf-8") as file:
    CONFIG = json.load(file)


st.set_page_config(
    page_title="Personal Finance Tracker",
    page_icon="₹",
    layout="wide",
)


@st.cache_data
def load_demo_data():
    path = BASE_DIR / CONFIG["data_file"]

    if path.exists():
        return pd.read_csv(path, parse_dates=["date"])

    return generate_transactions(
        CONFIG["records"],
        CONFIG["random_seed"],
    )


st.title("Personal Finance Tracker")
st.caption("Analyze transactions, spending patterns and unusual expenses.")

uploaded = st.file_uploader(
    "Upload your transaction CSV",
    type=["csv"],
)

try:
    if uploaded is not None:
        if uploaded.size > CONFIG.get("max_upload_mb", 25) * 1024 * 1024:
            st.error("Uploaded file exceeds the configured size limit.")
            st.stop()

        data = pd.read_csv(uploaded)
    else:
        data = load_demo_data()

    data = validate_transactions(data)

    summary = financial_summary(data)

    st.subheader("Financial overview")

    c1, c2, c3, c4 = st.columns(4)

    symbol = CONFIG.get("currency_symbol", "₹")

    c1.metric(
        "Total income",
        f"{symbol}{summary['total_income']:,.2f}",
    )

    c2.metric(
        "Total expenses",
        f"{symbol}{summary['total_expenses']:,.2f}",
    )

    c3.metric(
        "Net balance",
        f"{symbol}{summary['balance']:,.2f}",
    )

    c4.metric(
        "Savings rate",
        f"{summary['savings_rate']:.2f}%",
    )

    st.divider()

    st.subheader("Monthly transaction trends")

    monthly = monthly_summary(data)

    if not monthly.empty:
        trend = monthly.melt(
            id_vars="month",
            var_name="transaction_type",
            value_name="amount",
        )

        fig = px.line(
            trend,
            x="month",
            y="amount",
            color="transaction_type",
            markers=True,
            title="Monthly income and expenses",
        )

        st.plotly_chart(fig, use_container_width=True)

    st.subheader("Spending by category")

    categories = category_summary(data)

    if not categories.empty:
        left, right = st.columns(2)

        with left:
            fig = px.pie(
                categories,
                names="category",
                values="amount",
                title="Expense distribution",
            )
            st.plotly_chart(fig, use_container_width=True)

        with right:
            fig = px.bar(
                categories,
                x="category",
                y="amount",
                title="Category-wise expenses",
            )
            st.plotly_chart(fig, use_container_width=True)

    st.subheader("Transaction explorer")

    selected_type = st.selectbox(
        "Transaction type",
        ["All", "Income", "Expense"],
    )

    filtered = data.copy()

    if selected_type != "All":
        filtered = filtered[
            filtered["type"] == selected_type
        ]

    st.dataframe(
        filtered,
        use_container_width=True,
        hide_index=True,
    )

    csv_data = filtered.to_csv(index=False).encode("utf-8")

    st.download_button(
        "Download filtered transactions",
        data=csv_data,
        file_name="filtered_transactions.csv",
        mime="text/csv",
    )

    st.subheader("Unusual transaction detection")

    if st.button("Detect unusual transactions"):
        anomalies = detect_anomalies(
            data,
            CONFIG.get("anomaly_contamination", 0.02),
        )

        unusual = anomalies[anomalies["anomaly"]]

        st.write(f"Unusual transactions found: {len(unusual)}")
        st.dataframe(
            unusual,
            use_container_width=True,
            hide_index=True,
        )

except (ValueError, KeyError, OSError, pd.errors.ParserError) as exc:
    st.error(f"Unable to load or analyze the data: {exc}")
