
import json
from pathlib import Path

import pandas as pd
import streamlit as st


st.set_page_config(
    page_title="Finance Customer Segmentation",
    layout="wide"
)

st.title("Personal Finance Tracker")
st.subheader("Customer Segmentation Dashboard")

reports = Path("reports")

metrics_file = reports / "runtime_metrics.json"
cluster_file = reports / "customer_segments.csv"
plot_file = reports / "silhouette_analysis.png"

if not metrics_file.exists() or not cluster_file.exists():
    st.info("Run python main.py first.")
    st.stop()

metrics = json.loads(
    metrics_file.read_text(encoding="utf-8")
)

df = pd.read_csv(cluster_file)

col1, col2, col3, col4 = st.columns(4)

col1.metric("Total Customers", f"{metrics['records']:,}")
col2.metric("Optimal Clusters", metrics["optimal_k"])
col3.metric("Silhouette Score", round(metrics["best_silhouette"], 3))
col4.metric("Execution Time", f"{metrics['runtime_seconds']:.2f}s")

if plot_file.exists():
    st.subheader("Silhouette Analysis")
    st.image(str(plot_file), use_container_width=True)

st.subheader("Customer Segment Summary")

summary = df.groupby("cluster").agg(
    customers=("customer_id", "count"),
    average_income=("monthly_income", "mean"),
    average_spending=("monthly_spend", "mean"),
    average_savings=("savings_rate", "mean"),
    average_credit_usage=("credit_utilization", "mean")
).round(2)

st.dataframe(summary, use_container_width=True)

st.subheader("Customer Records")

selected = st.multiselect(
    "Filter clusters",
    sorted(df["cluster"].unique().tolist())
)

view = df[df["cluster"].isin(selected)] if selected else df

st.dataframe(view.head(1000), use_container_width=True)

st.download_button(
    "Download Customer Segments",
    df.to_csv(index=False),
    "customer_segments.csv",
    "text/csv"
)
