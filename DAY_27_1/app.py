
"""Streamlit dashboard for the Personal Finance Tracker."""

import json
from pathlib import Path

import pandas as pd
import streamlit as st


ROOT = Path(__file__).resolve().parent
REPORTS = ROOT / "reports"
DATA = ROOT / "data"

st.set_page_config(
    page_title="Personal Finance Feature Engineering",
    page_icon="💰",
    layout="wide"
)

st.title("Personal Finance Tracker")
st.subheader("Feature Engineering and R-squared Comparison")

metrics_file = REPORTS / "model_metrics.json"
performance_file = REPORTS / "performance.json"
predictions_file = REPORTS / "predictions.csv"
dataset_file = DATA / "personal_finance_75000.csv"

if not metrics_file.exists() or not predictions_file.exists():
    st.warning("Run `python main.py` first to generate the reports.")
    st.stop()

with metrics_file.open("r", encoding="utf-8") as file:
    metrics = json.load(file)

col1, col2, col3 = st.columns(3)

col1.metric("Records", f"{metrics['records']:,}")
col2.metric("Baseline R²", f"{metrics['baseline_r2']:.4f}")
col3.metric(
    "Engineered R²",
    f"{metrics['engineered_r2']:.4f}",
    delta=f"{metrics['r2_improvement']:.4f}"
)

st.divider()

st.subheader("Model performance")

comparison = pd.DataFrame({
    "Model": ["Baseline", "Engineered"],
    "R-squared": [
        metrics["baseline_r2"],
        metrics["engineered_r2"]
    ],
    "MAE": [
        metrics["baseline_mae"],
        metrics["engineered_mae"]
    ],
    "RMSE": [
        metrics["baseline_rmse"],
        metrics["engineered_rmse"]
    ]
})

st.dataframe(comparison, use_container_width=True, hide_index=True)

st.bar_chart(
    comparison.set_index("Model")[["R-squared"]]
)

st.subheader("Actual vs predicted savings")

predictions = pd.read_csv(predictions_file)

st.scatter_chart(
    predictions,
    x="actual_savings",
    y="engineered_prediction"
)

st.subheader("Prediction sample")
st.dataframe(predictions.head(20), use_container_width=True)

if performance_file.exists():
    with performance_file.open("r", encoding="utf-8") as file:
        performance = json.load(file)

    st.subheader("Pipeline performance")
    st.json(performance)

if dataset_file.exists():
    st.download_button(
        "Download generated dataset",
        data=dataset_file.read_bytes(),
        file_name=dataset_file.name,
        mime="text/csv"
    )
