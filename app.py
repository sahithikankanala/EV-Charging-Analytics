
from pathlib import Path

import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go

# --------------------------------------------------
# PAGE CONFIGURATION
# --------------------------------------------------

st.set_page_config(
    page_title="EV Charging Analytics",
    page_icon="⚡",
    layout="wide",
    initial_sidebar_state="expanded"
)

# --------------------------------------------------
# CUSTOM CSS
# --------------------------------------------------

st.markdown("""
<style>
    .stApp {
        background-color: #f4f7fb;
    }

    [data-testid="stSidebar"] {
        background-color: #101c35;
    }

    [data-testid="stSidebar"] * {
        color: #ffffff;
    }

    .main-title {
        font-size: 34px;
        font-weight: 700;
        color: #14213d;
        margin-bottom: 5px;
    }

    .subtitle {
        color: #64748b;
        font-size: 15px;
        margin-bottom: 25px;
    }

    .section-title {
        color: #14213d;
        font-size: 23px;
        font-weight: 650;
        margin-top: 20px;
        margin-bottom: 15px;
    }

    div[data-testid="stMetric"] {
        background-color: white;
        border: 1px solid #e2e8f0;
        padding: 18px;
        border-radius: 12px;
        box-shadow: 0 2px 8px rgba(15, 23, 42, 0.04);
    }

    div[data-testid="stMetricLabel"] {
        color: #64748b;
    }

    div[data-testid="stMetricValue"] {
        color: #14213d;
        font-weight: 700;
    }

    .info-box {
        background-color: white;
        padding: 18px;
        border-radius: 12px;
        border: 1px solid #e2e8f0;
        margin-bottom: 15px;
    }

    footer {
        visibility: hidden;
    }
</style>
""", unsafe_allow_html=True)


# --------------------------------------------------
# LOAD DATA
# --------------------------------------------------

@st.cache_data
def load_data():
    file_path = Path(__file__).parent / "data" / "ev_charging_cleaned.csv"

    if not file_path.exists():
        raise FileNotFoundError(
            f"Dataset not found at: {file_path}"
        )

    data = pd.read_csv(file_path)

    data["StartDatetime"] = pd.to_datetime(
        data["StartDatetime"], errors="coerce"
    )

    if "StartHour" not in data.columns:
        data["StartHour"] = data["StartDatetime"].dt.hour

    return data


try:
    df = load_data()
except Exception as error:
    st.error(f"Unable to load the dataset: {error}")
    st.stop()


# --------------------------------------------------
# SIDEBAR
# --------------------------------------------------

st.sidebar.title("EV Analytics")
st.sidebar.caption("Data Warehousing and Data Mining")

st.sidebar.markdown("---")

st.sidebar.subheader("Dashboard Navigation")

page = st.sidebar.radio(
    "Select Section",
    [
        "Project Overview",
        "Charging Analytics",
        "Demand Analysis",
        "Machine Learning",
        "K-Means Clustering",
        "Dataset"
    ]
)

st.sidebar.markdown("---")

st.sidebar.subheader("Data Filters")

locations = sorted(df["Location"].dropna().unique())

selected_locations = st.sidebar.multiselect(
    "Charging Locations",
    locations,
    default=locations
)

companies = sorted(df["ChargerCompany"].dropna().unique())

selected_companies = st.sidebar.multiselect(
    "Charger Companies",
    companies,
    default=companies
)

filtered_df = df[
    df["Location"].isin(selected_locations)
    & df["ChargerCompany"].isin(selected_companies)
].copy()

st.sidebar.markdown("---")

st.sidebar.caption(
    "Project: Electric Vehicle Charging Analytics"
)
st.sidebar.caption("CS 7050 | Kennesaw State University")


# --------------------------------------------------
# MAIN HEADER
# --------------------------------------------------

st.markdown(
    '<div class="main-title">Electric Vehicle Charging Analytics</div>',
    unsafe_allow_html=True
)

st.markdown(
    '<div class="subtitle">Exploring charging behavior, energy demand '
    'patterns, and machine learning insights.</div>',
    unsafe_allow_html=True
)

if filtered_df.empty:
    st.warning("No records match the selected filters. Change your filters.")
    st.stop()


# --------------------------------------------------
# REUSABLE CHART LAYOUT
# --------------------------------------------------

chart_layout = {
    "plot_bgcolor": "white",
    "paper_bgcolor": "white",
    "font": {"color": "#334155"},
    "margin": {"l": 20, "r": 20, "t": 55, "b": 30}
}


# --------------------------------------------------
# PROJECT OVERVIEW
# --------------------------------------------------

if page == "Project Overview":

    st.markdown(
        '<div class="section-title">Project Overview</div>',
        unsafe_allow_html=True
    )

    st.write(
        "This project analyzes electric vehicle charging transactions "
        "using data warehousing, OLAP operations, regression models, "
        "and K-Means clustering."
    )

    col1, col2, col3, col4 = st.columns(4)

    col1.metric(
        "Total Sessions",
        f"{len(filtered_df):,}"
    )

    col2.metric(
        "Average Demand",
        f"{filtered_df['Demand'].mean():.2f}"
    )

    col3.metric(
        "Average Duration",
        f"{filtered_df['Duration'].mean():.2f}"
    )

    col4.metric(
        "Locations",
        f"{filtered_df['Location'].nunique():,}"
    )

    st.markdown("---")

    st.markdown(
        '<div class="section-title">Project Components</div>',
        unsafe_allow_html=True
    )

    col1, col2 = st.columns(2)

    with col1:
        st.markdown("""
        <div class="info-box">
        <h4>Data Warehousing</h4>
        <p>PostgreSQL star schema with fact and dimension tables
        for organized charging transaction analysis.</p>
        </div>
        """, unsafe_allow_html=True)

        st.markdown("""
        <div class="info-box">
        <h4>Regression Analysis</h4>
        <p>Linear Regression and Random Forest models for
        estimating charging demand.</p>
        </div>
        """, unsafe_allow_html=True)

    with col2:
        st.markdown("""
        <div class="info-box">
        <h4>OLAP Analysis</h4>
        <p>Monthly, daily, location-based, and charger-based
        analysis of charging sessions.</p>
        </div>
        """, unsafe_allow_html=True)

        st.markdown("""
        <div class="info-box">
        <h4>K-Means Clustering</h4>
        <p>Grouping charging sessions based on duration,
        demand, and temporal characteristics.</p>
        </div>
        """, unsafe_allow_html=True)


# --------------------------------------------------
# CHARGING ANALYTICS
# --------------------------------------------------

elif page == "Charging Analytics":

    st.markdown(
        '<div class="section-title">Charging Analytics</div>',
        unsafe_allow_html=True
    )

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

    fig_monthly.update_traces(
        line=dict(color="#2563eb", width=3),
        marker=dict(size=8)
    )

    fig_monthly.update_layout(**chart_layout)

    st.plotly_chart(fig_monthly, use_container_width=True)

    col1, col2 = st.columns(2)

    location_data = (
        filtered_df.groupby("Location")
        .agg(
            Sessions=("Demand", "count"),
            Average_Demand=("Demand", "mean")
        )
        .reset_index()
    )

    with col1:
        fig_location = px.bar(
            location_data,
            x="Location",
            y="Sessions",
            title="Sessions by Location",
            color_discrete_sequence=["#2563eb"]
        )

        fig_location.update_layout(**chart_layout)

        st.plotly_chart(fig_location, use_container_width=True)

    with col2:
        fig_demand = px.bar(
            location_data,
            x="Location",
            y="Average_Demand",
            title="Average Demand by Location",
            color_discrete_sequence=["#0f766e"]
        )

        fig_demand.update_layout(**chart_layout)

        st.plotly_chart(fig_demand, use_container_width=True)

    hourly = (
        filtered_df.groupby("StartHour")
        .size()
        .reset_index(name="Sessions")
        .sort_values("StartHour")
    )

    fig_hourly = px.bar(
        hourly,
        x="StartHour",
        y="Sessions",
        title="Charging Sessions by Hour",
        color_discrete_sequence=["#6366f1"]
    )

    fig_hourly.update_layout(**chart_layout)

    st.plotly_chart(fig_hourly, use_container_width=True)

    charger_data = (
        filtered_df.groupby("ChargerCompany")
        .size()
        .reset_index(name="Sessions")
    )

    fig_charger = px.pie(
        charger_data,
        names="ChargerCompany",
        values="Sessions",
        title="Charging Sessions by Charger Company",
        hole=0.45
    )

    fig_charger.update_layout(**chart_layout)

    st.plotly_chart(fig_charger, use_container_width=True)


# --------------------------------------------------
# DEMAND ANALYSIS
# --------------------------------------------------

elif page == "Demand Analysis":

    st.markdown(
        '<div class="section-title">Demand Analysis</div>',
        unsafe_allow_html=True
    )

    col1, col2, col3 = st.columns(3)

    col1.metric(
        "Average Demand",
        f"{filtered_df['Demand'].mean():.2f}"
    )

    col2.metric(
        "Minimum Demand",
        f"{filtered_df['Demand'].min():.2f}"
    )

    col3.metric(
        "Maximum Demand",
        f"{filtered_df['Demand'].max():.2f}"
    )

    demand_by_location = (
        filtered_df.groupby("Location")["Demand"]
        .mean()
        .reset_index()
    )

    fig = px.bar(
        demand_by_location,
        x="Location",
        y="Demand",
        title="Average Demand by Location",
        color="Demand",
        color_continuous_scale="Blues"
    )

    fig.update_layout(**chart_layout)

    st.plotly_chart(fig, use_container_width=True)

    fig_scatter = px.scatter(
        filtered_df.sample(
            min(3000, len(filtered_df)),
            random_state=42
        ),
        x="Duration",
        y="Demand",
        color="ChargerType",
        title="Charging Duration vs Demand",
        opacity=0.6
    )

    fig_scatter.update_layout(**chart_layout)

    st.plotly_chart(fig_scatter, use_container_width=True)


# --------------------------------------------------
# MACHINE LEARNING
# --------------------------------------------------

elif page == "Machine Learning":

    st.markdown(
        '<div class="section-title">Machine Learning Evaluation</div>',
        unsafe_allow_html=True
    )

    st.write(
        "Two regression algorithms were evaluated for demand estimation."
    )

    model_results = pd.DataFrame({
        "Model": [
            "Linear Regression",
            "Random Forest"
        ],
        "MAE": [
            5.7031,
            3.3562
        ],
        "RMSE": [
            8.8187,
            6.1004
        ],
        "R2 Score": [
            0.5784,
            0.7983
        ]
    })

    st.dataframe(
        model_results.style.format({
            "MAE": "{:.4f}",
            "RMSE": "{:.4f}",
            "R2 Score": "{:.4f}"
        }),
        use_container_width=True,
        hide_index=True
    )

    col1, col2 = st.columns(2)

    with col1:
        fig_mae = px.bar(
            model_results,
            x="Model",
            y="MAE",
            title="Mean Absolute Error",
            color_discrete_sequence=["#2563eb"]
        )

        fig_mae.update_layout(**chart_layout)

        st.plotly_chart(fig_mae, use_container_width=True)

    with col2:
        fig_r2 = px.bar(
            model_results,
            x="Model",
            y="R2 Score",
            title="R² Score Comparison",
            color_discrete_sequence=["#0f766e"]
        )

        fig_r2.update_layout(**chart_layout)

        st.plotly_chart(fig_r2, use_container_width=True)

    st.markdown(
        '<div class="info-box">'
        '<h4>Model Observation</h4>'
        '<p>Random Forest achieved a lower MAE and RMSE and a higher '
        'R² score than Linear Regression in the reported evaluation.</p>'
        '</div>',
        unsafe_allow_html=True
    )


# --------------------------------------------------
# K-MEANS CLUSTERING
# --------------------------------------------------

elif page == "K-Means Clustering":

    st.markdown(
        '<div class="section-title">K-Means Clustering</div>',
        unsafe_allow_html=True
    )

    silhouette = pd.DataFrame({
        "Clusters": [2, 3, 4, 5, 6],
        "Silhouette Score": [
            0.3200,
            0.3081,
            0.2516,
            0.2459,
            0.2427
        ]
    })

    fig_silhouette = px.line(
        silhouette,
        x="Clusters",
        y="Silhouette Score",
        markers=True,
        title="Silhouette Score for Different K Values"
    )

    fig_silhouette.update_traces(
        line=dict(color="#2563eb", width=3),
        marker=dict(size=9)
    )

    fig_silhouette.update_layout(**chart_layout)

    st.plotly_chart(fig_silhouette, use_container_width=True)

    cluster_results = pd.DataFrame({
        "Cluster": ["Cluster 0", "Cluster 1"],
        "Sessions": [58909, 13947],
        "Average Duration": [96.83, 380.82],
        "Average Demand": [12.69, 37.53]
    })

    st.subheader("Cluster Summary")

    st.dataframe(
        cluster_results,
        use_container_width=True,
        hide_index=True
    )

    col1, col2 = st.columns(2)

    col1.metric("Cluster 0 Sessions", "58,909")
    col2.metric("Cluster 1 Sessions", "13,947")

    st.markdown(
        '<div class="info-box">'
        '<h4>Clustering Observation</h4>'
        '<p>Cluster 0 contains sessions with lower average duration '
        'and demand. Cluster 1 contains sessions with higher average '
        'duration and demand. K=2 achieved the highest silhouette score '
        'among the tested values.</p>'
        '</div>',
        unsafe_allow_html=True
    )


# --------------------------------------------------
# DATASET
# --------------------------------------------------

elif page == "Dataset":

    st.markdown(
        '<div class="section-title">Dataset Explorer</div>',
        unsafe_allow_html=True
    )

    st.write(
        "Explore the charging transaction records using the selected filters."
    )

    st.metric(
        "Filtered Records",
        f"{len(filtered_df):,}"
    )

    st.dataframe(
        filtered_df,
        use_container_width=True,
        hide_index=True
    )

    csv = filtered_df.to_csv(index=False).encode("utf-8")

    st.download_button(
        label="Download Filtered Dataset",
        data=csv,
        file_name="ev_charging_filtered.csv",
        mime="text/csv"
    )


# --------------------------------------------------
# FOOTER
# --------------------------------------------------

st.markdown("---")

st.markdown(
    "<center><p style='color:#64748b;'>"
    "Electric Vehicle Charging Analytics | CS 7050 | "
    "Kennesaw State University"
    "</p></center>",
    unsafe_allow_html=True
)
