import streamlit as st
import sqlite3
import pandas as pd
import plotly.express as px
from sklearn.cluster import KMeans
from sklearn.preprocessing import StandardScaler
from sklearn.metrics import silhouette_score

# Page Config
st.set_page_config(page_title="Enterprise Customer Intelligence Platform", layout="wide")
st.title("🚀 Enterprise Customer Intelligence & AI Platform")
st.markdown("Advanced Behavioral Segmentation using SQL-engineered feature stores and Unsupervised Learning.")

# Load data
conn = sqlite3.connect("ecommerce.db")
df = pd.read_sql("SELECT * FROM segmented_customers", conn)
conn.close()

# --- MACHINE LEARNING ENGINE ---
features = df[['RecencyDays', 'Frequency', 'TotalSpend']]
scaler = StandardScaler()
scaled_features = scaler.fit_transform(features)

# Run K-Means
kmeans = KMeans(n_clusters=4, random_state=42, n_init=10)
df['AI_Cluster'] = kmeans.fit_predict(scaled_features)

# Calculate ML Silhouette Score to prove model validity
sil_score = silhouette_score(scaled_features, df['AI_Cluster'])

df['AI_Cluster'] = df['AI_Cluster'].map({
    0: 'Cluster Alpha (High-Value Champions)',
    1: 'Cluster Beta (At-Risk Casuals)',
    2: 'Cluster Gamma (New/Emerging)',
    3: 'Cluster Delta (Hibernating Core)'
})

# --- TOP LEVEL KPI METRICS ---
total_revenue = df["TotalSpend"].sum()
total_customers = df["CustomerID"].nunique()
avg_spend = df["TotalSpend"].mean()

col1, col2, col3 = st.columns(3)
col1.metric("Total Revenue Distributed", f"${total_revenue:,.2f}")
col2.metric("Total Active Database", f"{total_customers} Customers")
col3.metric("Avg Customer Lifetime Value", f"${avg_spend:,.2f}")

st.markdown("---")

# --- SIDEBAR INTERACTIVE FILTERS ---
st.sidebar.header("🎯 Target Cohort Filtering")
segment_type = st.sidebar.radio("Choose Segmentation Method:", ["SQL Business Rules", "AI Machine Learning Clusters"])

if segment_type == "SQL Business Rules":
    cohort_options = ["All"] + list(df["CustomerSegment"].unique())
    selected_cohort = st.sidebar.selectbox("Select SQL Segment:", cohort_options)
    filtered_df = df if selected_cohort == "All" else df[df["CustomerSegment"] == selected_cohort]
else:
    cohort_options = ["All"] + list(df["AI_Cluster"].unique())
    selected_cohort = st.sidebar.selectbox("Select AI Cluster:", cohort_options)
    filtered_df = df if selected_cohort == "All" else df[df["AI_Cluster"] == selected_cohort]

# Display ML validation metric in sidebar
st.sidebar.markdown("---")
st.sidebar.header("🤖 Model Validation metrics")
st.sidebar.metric(label="K-Means Silhouette Score", value=f"{sil_score:.3f}", help="Scores closer to 1 indicate highly distinct, well-separated clusters.")

# --- NEW FEATURE: AI CUSTOMER 360 LOOKUP ---
st.sidebar.markdown("---")
st.sidebar.header("🔍 Customer 360 Profile Search")
search_id = st.sidebar.text_input("Enter Customer ID (e.g., 10118):", "")

if search_id:
    try:
        user_row = df[df['CustomerID'] == int(search_id)]
        if not user_row.empty:
            st.sidebar.success(f"👤 Profile Found for ID: {search_id}")
            st.sidebar.write(f"**SQL Segment:** {user_row['CustomerSegment'].values[0]}")
            st.sidebar.write(f"**AI Assignment:** {user_row['AI_Cluster'].values[0]}")
            st.sidebar.write(f"**Total Spend:** ${user_row['TotalSpend'].values[0]:,.2f}")
            st.sidebar.write(f"**Orders Placed:** {user_row['Frequency'].values[0]}")
        else:
            st.sidebar.error("Customer ID not found in database.")
    except ValueError:
        st.sidebar.error("Please enter a valid numeric ID.")

# --- VISUALIZATIONS TABS ---
tab1, tab2 = st.tabs(["📊 Standard Business Insights", "🤖 Advanced 3D AI Cluster Space"])

with tab1:
    chart_col1, chart_col2 = st.columns(2)
    with chart_col1:
        st.subheader("Customer Distribution %")
        color_col = "CustomerSegment" if segment_type == "SQL Business Rules" else "AI_Cluster"
        fig_pie = px.pie(df, names=color_col, hole=0.4, color_discrete_sequence=px.colors.qualitative.Pastel)
        st.plotly_chart(fig_pie, use_container_width=True)
    with chart_col2:
        st.subheader("Total Revenue Breakdown")
        rev_df = df.groupby(color_col)["TotalSpend"].sum().reset_index()
        fig_bar = px.bar(rev_df, x=color_col, y="TotalSpend", color=color_col, color_discrete_sequence=px.colors.qualitative.Safe)
        st.plotly_chart(fig_bar, use_container_width=True)

with tab2:
    st.subheader("Unsupervised Learning: 3D Behavioral Space")
    st.markdown("This 3D model projects customers across Recency, Frequency, and Monetary axes. Rotate and hover to see how the AI isolates distinct purchasing patterns.")
    
    fig_3d = px.scatter_3d(
        df, 
        x='RecencyDays', 
        y='Frequency', 
        z='TotalSpend',
        color='AI_Cluster',
        hover_data=['CustomerID', 'CustomerSegment'],
        opacity=0.8,
        color_discrete_sequence=px.colors.qualitative.Vivid,
        height=600
    )
    st.plotly_chart(fig_3d, use_container_width=True)

st.markdown("---")

# --- ACTIONABLE DIRECT MARKETING REGISTRY & EXPORT ---
st.subheader(f"📋 Operational Registry: {selected_cohort} ({len(filtered_df)} Targets Found)")

csv_data = filtered_df[["CustomerID", "CustomerSegment", "AI_Cluster", "RecencyDays", "Frequency", "TotalSpend"]].to_csv(index=False)

st.download_button(
    label="📥 Export Target Cohort to CSV Spreadsheet",
    data=csv_data,
    file_name=f"targeted_cohort_{selected_cohort.lower().replace(' ', '_')}.csv",
    mime="text/csv",
)

st.dataframe(
    filtered_df[["CustomerID", "CustomerSegment", "AI_Cluster", "RecencyDays", "Frequency", "TotalSpend"]].sort_values(by="TotalSpend", ascending=False),
    use_container_width=True,
    hide_index=True
)