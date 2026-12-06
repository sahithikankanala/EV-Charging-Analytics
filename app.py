
import streamlit as st
import pandas as pd
import plotly.express as px

st.set_page_config(
    page_title="EV Charging Analytics",
    page_icon="",
    layout="wide"
)

@st.cache_data
def load_data():
    return pd.read_csv("data/ev_charging_cleaned.csv")

df = load_data()
df["StartDatetime"] = pd.to_datetime(df["StartDatetime"])

st.title("Electric Vehicle Charging Analytics")
st.write(
    "An interactive dashboard for exploring EV charging activity, "
    "energy demand patterns, and machine learning results."
)

# Sidebar filters
st.sidebar.header("Data Filters")

locations = sorted(df["Location"].dropna().unique())
selected_locations = st.sidebar.multiselect(
    "Select Locations",
    locations,
    default=locations
)

companies = sorted(df["ChargerCompany"].dropna().unique())
selected_companies = st.sidebar.multiselect(
    "Select Charger Companies",
    companies,
    default=companies
)

filtered_df = df[
    (df["Location"].isin(selected_locations)) &
    (df["ChargerCompany"].isin(selected_companies))
].copy()

if filtered_df.empty:
    st.warning("No records match the selected filters.")
    st.stop()

# Overview
st.header("Charging Overview")

col1, col2, col3, col4 = st.columns(4)

col1.metric("Total Sessions", f"{len(filtered_df):,}")
col2.metric("Average Demand", f"{filtered_df['Demand'].mean():.2f}")
col3.metric("Average Duration", f"{filtered_df['Duration'].mean():.2f}")
col4.metric("Locations", f"{filtered_df['Location'].nunique():,}")

st.divider()

# Monthly trends
st.header("Charging Activity Over Time")

monthly = (
    filtered_df
    .groupby(filtered_df["StartDatetime"].dt.to_period("M"))
    .size()
    .reset_index(name="Sessions")
)

monthly["Month"] = monthly["StartDatetime"].astype(str)

fig_monthly = px.line(
    monthly,
    x="Month",
    y="Sessions",
    markers=True,
    title="Monthly Charging Sessions"
)

st.plotly_chart(fig_monthly, use_container_width=True)

# Location analysis
st.header("Location Analysis")

location_data = (
    filtered_df.groupby("Location")
    .agg(
        Sessions=("Demand", "count"),
        Average_Demand=("Demand", "mean")
    )
    .reset_index()
)

col1, col2 = st.columns(2)

with col1:
    fig_location = px.bar(
        location_data,
        x="Location",
        y="Sessions",
        title="Charging Sessions by Location"
    )
    st.plotly_chart(fig_location, use_container_width=True)

with col2:
    fig_demand = px.bar(
        location_data,
        x="Location",
        y="Average_Demand",
        title="Average Demand by Location"
    )
    st.plotly_chart(fig_demand, use_container_width=True)

# Hourly analysis
st.header("Charging Patterns by Hour")

if "StartHour" not in filtered_df.columns:
    filtered_df["StartHour"] = filtered_df["StartDatetime"].dt.hour

hourly = (
    filtered_df.groupby("StartHour")
    .size()
    .reset_index(name="Sessions")
)

fig_hourly = px.bar(
    hourly,
    x="StartHour",
    y="Sessions",
    title="Charging Sessions by Hour"
)

st.plotly_chart(fig_hourly, use_container_width=True)

# Charger analysis
st.header("Charger Analysis")

charger_data = (
    filtered_df.groupby("ChargerCompany")
    .size()
    .reset_index(name="Sessions")
)

fig_charger = px.bar(
    charger_data,
    x="ChargerCompany",
    y="Sessions",
    title="Sessions by Charger Company"
)

st.plotly_chart(fig_charger, use_container_width=True)

# Machine learning results
st.header("Machine Learning Model Evaluation")

model_results = pd.DataFrame({
    "Model": ["Linear Regression", "Random Forest"],
    "MAE": [5.7031, 3.3562],
    "RMSE": [8.8187, 6.1004],
    "R2 Score": [0.5784, 0.7983]
})

st.dataframe(model_results, use_container_width=True)

fig_models = px.bar(
    model_results,
    x="Model",
    y="R2 Score",
    title="Regression Model Comparison",
    text="R2 Score"
)

st.plotly_chart(fig_models, use_container_width=True)

# K-Means results
st.header("K-Means Clustering Analysis")

cluster_results = pd.DataFrame({
    "Cluster": ["Cluster 0", "Cluster 1"],
    "Sessions": [58909, 13947],
    "Average Duration": [96.83, 380.82],
    "Average Demand": [12.69, 37.53]
})

st.dataframe(cluster_results, use_container_width=True)

st.caption(
    "Clustering evaluation: K=2 achieved the highest silhouette score "
    "(0.3200) among the tested values of K=2 through K=6."
)

# Dataset preview
st.header("Dataset Preview")
st.dataframe(filtered_df.head(20), use_container_width=True)

st.caption("EV Charging Analytics Project | CS 7050")
