
"""Interactive Student Attendance Portal dashboard."""

from pathlib import Path

import pandas as pd
import plotly.express as px
import streamlit as st

from src.dashboard_utils import (
    prepare_attendance_data,
    calculate_kpis,
    daily_attendance,
    monthly_attendance,
    student_summary
)


DATA_FILE = Path("data/attendance_60000.csv")

st.set_page_config(
    page_title="Student Attendance Portal",
    page_icon="📊",
    layout="wide"
)


@st.cache_data(show_spinner="Loading attendance records...")
def load_data(file_path):
    """Load attendance records from CSV."""
    if not Path(file_path).exists():
        raise FileNotFoundError(
            "Attendance dataset not found. Run `python main.py` first."
        )

    data = pd.read_csv(file_path)
    data["date"] = pd.to_datetime(data["date"], errors="raise")

    return prepare_attendance_data(data)


st.title("📊 Student Attendance Portal")
st.caption("Interactive historical attendance analysis")

try:
    data = load_data(str(DATA_FILE))

except (FileNotFoundError, ValueError, KeyError, OSError) as error:
    st.error(str(error))
    st.info("Generate the dataset by running `python main.py`.")
    st.stop()

st.sidebar.header("Dashboard Filters")

departments = sorted(data["department"].unique().tolist())

selected_departments = st.sidebar.multiselect(
    "Department",
    options=departments,
    default=departments
)

statuses = sorted(data["status"].unique().tolist())

selected_statuses = st.sidebar.multiselect(
    "Attendance status",
    options=statuses,
    default=statuses
)

minimum_date = data["date"].min().date()
maximum_date = data["date"].max().date()

date_range = st.sidebar.date_input(
    "Date range",
    value=(minimum_date, maximum_date),
    min_value=minimum_date,
    max_value=maximum_date
)

if len(date_range) != 2:
    st.warning("Select both a start date and an end date.")
    st.stop()

start_date, end_date = date_range

filtered = data[
    data["department"].isin(selected_departments)
    & data["status"].isin(selected_statuses)
    & data["date"].between(
        pd.Timestamp(start_date),
        pd.Timestamp(end_date)
    )
].copy()

if filtered.empty:
    st.warning("No records match the selected filters.")
    st.stop()

kpis = calculate_kpis(filtered)

st.subheader("Attendance overview")

metric1, metric2, metric3, metric4 = st.columns(4)

metric1.metric("Records", f"{kpis['total_records']:,}")
metric2.metric("Students", f"{kpis['total_students']:,}")
metric3.metric("Attendance rate", f"{kpis['attendance_rate']:.2f}%")
metric4.metric("Absence rate", f"{kpis['absence_rate']:.2f}%")

st.divider()

left, right = st.columns(2)

with left:
    st.subheader("Attendance status distribution")

    status_counts = (
        filtered["status"]
        .value_counts()
        .rename_axis("status")
        .reset_index(name="records")
    )

    figure = px.pie(
        status_counts,
        names="status",
        values="records",
        hole=0.45,
        title="Distribution of attendance statuses"
    )

    st.plotly_chart(figure, use_container_width=True)

with right:
    st.subheader("Daily attendance trend")

    daily = daily_attendance(filtered)

    figure = px.line(
        daily,
        x="date",
        y="attendance_rate",
        markers=True,
        title="Daily attendance percentage",
        labels={
            "date": "Date",
            "attendance_rate": "Attendance (%)"
        }
    )

    figure.update_yaxes(range=[0, 100])
    st.plotly_chart(figure, use_container_width=True)

st.divider()

st.subheader("Monthly attendance history")

monthly = monthly_attendance(filtered)

monthly_figure = px.bar(
    monthly,
    x="month",
    y="attendance_rate",
    text_auto=".1f",
    title="Monthly attendance percentage",
    labels={
        "month": "Month",
        "attendance_rate": "Attendance (%)"
    }
)

monthly_figure.update_yaxes(range=[0, 100])
st.plotly_chart(monthly_figure, use_container_width=True)

st.divider()

st.subheader("Department comparison")

department_data = (
    filtered[filtered["status"] != "Leave"]
    .groupby("department", as_index=False)
    .agg(
        attendance_rate=("attended", "mean"),
        total_records=("student_id", "count")
    )
)

department_data["attendance_rate"] *= 100

department_figure = px.bar(
    department_data,
    x="department",
    y="attendance_rate",
    color="department",
    title="Attendance percentage by department",
    labels={
        "department": "Department",
        "attendance_rate": "Attendance (%)"
    }
)

department_figure.update_yaxes(range=[0, 100])
st.plotly_chart(department_figure, use_container_width=True)

st.divider()

st.subheader("Student attendance performance")

summary = student_summary(filtered)

if not summary.empty:
    low_attendance = summary[
        summary["attendance_rate"] < 75
    ]

    st.metric(
        "Students below 75% attendance",
        len(low_attendance)
    )

    student_figure = px.histogram(
        summary,
        x="attendance_rate",
        nbins=20,
        title="Distribution of student attendance percentages",
        labels={"attendance_rate": "Attendance (%)"}
    )

    student_figure.update_xaxes(range=[0, 100])
    st.plotly_chart(student_figure, use_container_width=True)

    st.dataframe(
        summary,
        use_container_width=True,
        hide_index=True
    )

st.divider()

st.subheader("Filtered attendance records")

st.dataframe(
    filtered,
    use_container_width=True,
    hide_index=True
)

csv_data = filtered.to_csv(index=False).encode("utf-8")

st.download_button(
    label="Download filtered attendance CSV",
    data=csv_data,
    file_name="filtered_attendance.csv",
    mime="text/csv"
)

st.caption(
    f"Displaying {len(filtered):,} matching records "
    f"from the {len(data):,}-record dataset."
)
