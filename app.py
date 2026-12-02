
import streamlit as st
import pandas as pd
import plotly.express as px

# Page title
st.title("Historical Sales Analysis")

# Sample sales data
data = {
    'Date': ['2024-01-01', '2024-02-01', '2024-03-01',
             '2024-04-01', '2024-05-01', '2024-06-01'],
    'Sales': [12000, 15000, 18000, 14000, 22000, 25000],
    'Profit': [3000, 4000, 5000, 3500, 6000, 7000]
}

df = pd.DataFrame(data)
df['Date'] = pd.to_datetime(df['Date'])

# Display dataset
st.subheader("Sales Data")
st.dataframe(df)

# Sales chart
st.subheader("Monthly Sales")
fig = px.line(df, x='Date', y='Sales',
              title='Historical Sales Trend',
              markers=True)
st.plotly_chart(fig, width="stretch")

# Profit chart
st.subheader("Monthly Profit")
fig2 = px.bar(df, x='Date', y='Profit',
              title='Monthly Profit Analysis')
st.plotly_chart(fig2, width="stretch")

# Sales summary
st.subheader("Sales Summary")
st.metric("Total Sales", df['Sales'].sum())
st.metric("Total Profit", df['Profit'].sum())
