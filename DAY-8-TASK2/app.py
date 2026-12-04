
import streamlit as st
import pandas as pd
import plotly.express as px
from analysis import (
    load_data,
    get_statistics,
    monthly_borrowing,
    popular_books,
    category_analysis
)
# Page configuration
st.set_page_config(
    page_title="Library Analytics",
    page_icon="📚",
    layout="wide"
)
# Dashboard title
st.title("📚 Library Borrowing Analytics")
st.write("Explore library borrowing patterns and book usage.")
# Load data safely
try:
    df = load_data()
except (FileNotFoundError, ValueError) as error:
    st.error(f"Unable to load library data: {error}")
    st.stop()
# Sidebar filters
st.sidebar.header("Dashboard Filters")
categories = sorted(df["category"].unique())
selected_categories = st.sidebar.multiselect(
    "Select book categories",
    categories,
    default=categories
)
min_date = df["issue_date"].min().date()
max_date = df["issue_date"].max().date()
selected_dates = st.sidebar.date_input(
    "Select issue date range",
    value=(min_date, max_date),
    min_value=min_date,
    max_value=max_date
)
if len(selected_dates) == 2:
    start_date, end_date = selected_dates
    filtered_df = df[
        (df["category"].isin(selected_categories)) &
        (df["issue_date"].dt.date >= start_date) &
        (df["issue_date"].dt.date <= end_date)
    ]
else:
    filtered_df = df.iloc[0:0]
st.divider()
# Dashboard metrics
st.subheader("Library Overview")
if filtered_df.empty:
    st.warning("No borrowing records found for the selected filters.")
    st.stop()
stats = get_statistics(filtered_df)
col1, col2, col3, col4 = st.columns(4)
col1.metric("Total Issued", stats["total_issued"])
col2.metric("Returned", stats["returned"])
col3.metric("Currently Borrowed", stats["borrowed"])
col4.metric("Overdue", stats["overdue"])
st.divider()
# Monthly borrowing chart
st.subheader("📈 Monthly Borrowing Trends")
monthly_data = monthly_borrowing(filtered_df)
fig1 = px.line(
    monthly_data,
    x="month",
    y="borrowings",
    markers=True,
    title="Books Issued Each Month"
)
st.plotly_chart(fig1, use_container_width=True)
# Popular books chart
st.subheader("🏆 Most Borrowed Books")
book_data = popular_books(filtered_df)
fig2 = px.bar(
    book_data,
    x="book_name",
    y="borrow_count",
    color="borrow_count",
    title="Popular Books",
    labels={
        "book_name": "Book Name",
        "borrow_count": "Number of Borrowings"
    }
)
st.plotly_chart(fig2, use_container_width=True)
# Category analysis
st.subheader("📊 Borrowing by Category")
category_data = category_analysis(filtered_df)
fig3 = px.pie(
    category_data,
    names="category",
    values="borrow_count",
    title="Category-wise Borrowing Distribution",
    hole=0.4
)
st.plotly_chart(fig3, use_container_width=True)
# Borrowing records
st.subheader("📋 Borrowing History")
st.dataframe(
    filtered_df,
    use_container_width=True,
    hide_index=True
)
# Footer
st.divider()
st.caption("Library Management Analytics | Built with Python and Streamlit")
st.caption("Dataset contains simulated library borrowing records.")
