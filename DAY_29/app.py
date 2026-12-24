import json
from pathlib import Path

import pandas as pd
import streamlit as st

from src.pipeline import run_pipeline


BASE_DIR = Path(__file__).resolve().parent

with open(BASE_DIR / "config.json", encoding="utf-8") as file:
    CONFIG = json.load(file)

DATA_PATH = BASE_DIR / CONFIG["output_file"]


@st.cache_data
def load_jobs(path, modified_time):
    return pd.read_csv(path)


def get_jobs():
    if not DATA_PATH.exists():
        run_pipeline(BASE_DIR / "config.json")

    return load_jobs(
        str(DATA_PATH),
        DATA_PATH.stat().st_mtime
    )


st.set_page_config(
    page_title="Job Board Platform",
    page_icon="💼",
    layout="wide"
)

st.title("💼 Job Board Platform")
st.caption("Explore opportunities and analyse job market trends.")

try:
    jobs = get_jobs()

    # Sidebar filters
    st.sidebar.header("Find Your Job")

    search = st.sidebar.text_input(
        "Search job title or skills"
    )

    locations = st.sidebar.multiselect(
        "Location",
        sorted(jobs["location"].unique())
    )

    job_types = st.sidebar.multiselect(
        "Employment Type",
        sorted(jobs["job_type"].unique())
    )

    experience = st.sidebar.multiselect(
        "Experience Level",
        sorted(jobs["experience_level"].unique())
    )

    remote_only = st.sidebar.checkbox(
        "Remote jobs only"
    )

    filtered = jobs.copy()

    if search:
        filtered = filtered[
            filtered["title"].str.contains(
                search, case=False, na=False
            )
            | filtered["skills"].str.contains(
                search, case=False, na=False
            )
        ]

    if locations:
        filtered = filtered[
            filtered["location"].isin(locations)
        ]

    if job_types:
        filtered = filtered[
            filtered["job_type"].isin(job_types)
        ]

    if experience:
        filtered = filtered[
            filtered["experience_level"].isin(experience)
        ]

    if remote_only:
        filtered = filtered[filtered["remote"] == True]

    # Dashboard metrics
    st.subheader("Job Market Overview")

    col1, col2, col3, col4 = st.columns(4)

    col1.metric("Total Jobs", f"{len(filtered):,}")
    col2.metric(
        "Companies",
        f"{filtered['company'].nunique():,}"
    )
    col3.metric(
        "Average Salary",
        f"₹{filtered['average_salary'].mean():,.0f}"
        if not filtered.empty else "₹0"
    )
    col4.metric(
        "Remote Jobs",
        f"{filtered['remote'].sum():,}"
    )

    st.divider()

    # Navigation
    tab1, tab2 = st.tabs(
        ["🔎 Explore Jobs", "📊 Market Analysis"]
    )

    with tab1:
        st.subheader("Available Opportunities")

        if filtered.empty:
            st.warning("No matching jobs found.")
        else:
            display_columns = [
                "title",
                "company",
                "location",
                "job_type",
                "experience_level",
                "salary_min",
                "salary_max",
                "skills"
            ]

            st.dataframe(
                filtered[display_columns],
                use_container_width=True,
                hide_index=True
            )

    with tab2:
        st.subheader("Job Market Insights")

        if filtered.empty:
            st.info("No data available for these filters.")
        else:
            col1, col2 = st.columns(2)

            with col1:
                st.write("Jobs by Employment Type")
                st.bar_chart(
                    filtered["job_type"].value_counts()
                )

            with col2:
                st.write("Jobs by Location")
                st.bar_chart(
                    filtered["location"].value_counts()
                )

            st.write("Average Salary by Job Title")

            salary_data = (
                filtered.groupby("title")["average_salary"]
                .mean()
                .sort_values(ascending=False)
            )

            st.bar_chart(salary_data)

            st.write("Experience Level Distribution")

            st.bar_chart(
                filtered["experience_level"].value_counts()
            )

            st.write("Salary Distribution")

            st.line_chart(
                filtered.groupby("salary_category")[
                    "average_salary"
                ].mean()
            )

except (OSError, ValueError, KeyError) as error:
    st.error(f"Unable to load the Job Board Platform: {error}")
