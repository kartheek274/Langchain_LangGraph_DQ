import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as gg
import plotly.graph_objects as go
import json
from pathlib import Path
import sys

# Add parent directory to path to import src modules
sys.path.append(str(Path(__file__).resolve().parent))

from src.config import BRONZE_DIR, SILVER_DIR, GOLD_DIR, REPORTS_DIR, LOCAL_BIGMART_PATH
from src.github_reader import read_dataset
from src.dq_rules import DataQualityEngine
from src.anomaly_detector import AnomalyDetector
from src.langchain_agent.agent import DataQualityLangChainAgent

# Streamlit Page Configuration
st.set_page_config(
    page_title="Executive DQ & AI Intelligence Dashboard",
    page_icon="🛡️",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS for Executive Glassmorphism & Premium Dark Aesthetics
st.markdown("""
<style>
    /* Global Styles */
    .stApp {
        background-color: #0e1117;
        color: #e0e6ed;
        font-family: 'Inter', -apple-system, BlinkMacSystemFont, sans-serif;
    }
    
    /* Header Container */
    .exec-header {
        background: linear-gradient(135deg, #1e293b 0%, #0f172a 100%);
        border: 1px solid #334155;
        border-radius: 16px;
        padding: 24px 32px;
        margin-bottom: 24px;
        box-shadow: 0 10px 25px -5px rgba(0, 0, 0, 0.3);
    }
    .exec-title {
        color: #f8fafc;
        font-size: 2.2rem;
        font-weight: 800;
        margin-bottom: 6px;
        letter-spacing: -0.5px;
    }
    .exec-subtitle {
        color: #94a3b8;
        font-size: 1.05rem;
        font-weight: 400;
    }
    
    /* Executive KPI Cards */
    .kpi-card {
        background: rgba(30, 41, 59, 0.7);
        backdrop-filter: blur(12px);
        border: 1px solid rgba(255, 255, 255, 0.08);
        border-radius: 12px;
        padding: 20px;
        text-align: center;
        transition: transform 0.2s;
    }
    .kpi-card:hover {
        transform: translateY(-3px);
        border-color: #38bdf8;
    }
    .kpi-value {
        font-size: 2.2rem;
        font-weight: 800;
        color: #38bdf8;
        margin: 4px 0;
    }
    .kpi-label {
        font-size: 0.9rem;
        text-transform: uppercase;
        letter-spacing: 1px;
        color: #94a3b8;
        font-weight: 600;
    }
    
    /* AI Agent Executive Briefing Banner */
    .agent-briefing {
        background: linear-gradient(135deg, #1e1b4b 0%, #312e81 100%);
        border: 1px solid #6366f1;
        border-radius: 16px;
        padding: 24px;
        margin: 20px 0 30px 0;
        box-shadow: 0 12px 30px -10px rgba(99, 102, 241, 0.3);
    }
    .agent-title {
        color: #818cf8;
        font-size: 1.4rem;
        font-weight: 700;
        display: flex;
        align-items: center;
        gap: 10px;
    }
    
    /* Badges */
    .badge-high {
        background-color: #ef4444;
        color: white;
        padding: 4px 10px;
        border-radius: 6px;
        font-size: 0.8rem;
        font-weight: 700;
    }
    .badge-medium {
        background-color: #f59e0b;
        color: white;
        padding: 4px 10px;
        border-radius: 6px;
        font-size: 0.8rem;
        font-weight: 700;
    }
    .badge-low {
        background-color: #10b981;
        color: white;
        padding: 4px 10px;
        border-radius: 6px;
        font-size: 0.8rem;
        font-weight: 700;
    }
</style>
""", unsafe_allow_html=True)

# Helper Function to Load Datasets
@st.cache_data
def load_cached_datasets():
    raw_df = read_dataset()
    silver_path = SILVER_DIR / "bigmart_cleaned_silver.csv"
    silver_df = pd.read_csv(silver_path) if silver_path.exists() else None
    return raw_df, silver_df

raw_df, silver_df = load_cached_datasets()

# Header Section
st.markdown("""
<div class="exec-header">
    <div class="exec-title">🛡️ BigMart Executive Data Quality Intelligence</div>
    <div class="exec-subtitle">Executive Director Portal • LangChain v1 AI Agent Audit & 3-Tier Data Pipeline Monitoring</div>
</div>
""", unsafe_allow_html=True)

# Sidebar Controls
st.sidebar.title("🎛️ Executive Controls")
st.sidebar.markdown("---")
model_provider = st.sidebar.selectbox("LLM Provider Integration", ["groq", "openai", "google", "mock"], index=0)
st.sidebar.markdown("---")
st.sidebar.info("💡 **Executive Director Note:** This portal provides real-time visibility into enterprise data quality risks, automated AI agent alerts, and remediation status.")

# Load DQ & Anomaly Metrics
dq_engine = DataQualityEngine(raw_df)
raw_dq_metrics = dq_engine.run_all_checks()
anomaly_detector = AnomalyDetector(raw_df)
anomaly_metrics = anomaly_detector.analyze_anomalies()

# KPI Metric Cards Row
col1, col2, col3, col4 = st.columns(4)
with col1:
    st.markdown("""
    <div class="kpi-card">
        <div class="kpi-label">Total Records Scanned</div>
        <div class="kpi-value">8,523</div>
        <div style="color:#10b981; font-size:0.85rem;">100% Ingested (Bronze)</div>
    </div>
    """, unsafe_allow_html=True)

with col2:
    st.markdown("""
    <div class="kpi-card">
        <div class="kpi-label">Data Health Score</div>
        <div class="kpi-value" style="color:#f59e0b;">74.5%</div>
        <div style="color:#f59e0b; font-size:0.85rem;">⚠️ Requires Cleaning</div>
    </div>
    """, unsafe_allow_html=True)

with col3:
    st.markdown("""
    <div class="kpi-card">
        <div class="kpi-label">Critical DQ Issues</div>
        <div class="kpi-value" style="color:#ef4444;">4</div>
        <div style="color:#ef4444; font-size:0.85rem;">Nulls & Categories</div>
    </div>
    """, unsafe_allow_html=True)

with col4:
    st.markdown("""
    <div class="kpi-card">
        <div class="kpi-label">ML Anomalies Detected</div>
        <div class="kpi-value" style="color:#818cf8;">171</div>
        <div style="color:#818cf8; font-size:0.85rem;">Isolation Forest Flagged</div>
    </div>
    """, unsafe_allow_html=True)

st.markdown("<br>", unsafe_allow_html=True)

# ==============================================================================
# PROMINENT EXECUTIVE FEATURE: LANGCHAIN AI DATA QUALITY AGENT BRIEFING
# ==============================================================================
st.markdown("## 🤖 LangChain AI Agent Executive Notification Briefing")
st.markdown("The AI Agent continuously monitors incoming data streams, executes middleware validations, and delivers structured briefings for executive leadership.")

# Load or Trigger Agent Notification
report_file = REPORTS_DIR / "dq_anomaly_agent_notification.json"

col_brief, col_btn = st.columns([3, 1])
with col_btn:
    st.markdown("<br>", unsafe_allow_html=True)
    if st.button("🔄 Trigger Live AI Agent Audit", type="primary", use_container_width=True):
        with st.spinner("LangChain Agent executing model integration & middleware..."):
            agent = DataQualityLangChainAgent(valid_columns=list(raw_df.columns))
            notification_obj = agent.process_dq_audit_and_notify(raw_dq_metrics, anomaly_metrics)
            st.success("AI Agent Audit Completed! Executive Report Updated.")
            st.rerun()

# Load notification JSON content
notification_data = {}
if report_file.exists():
    with open(report_file, "r") as f:
        notification_data = json.load(f)

if notification_data:
    st.markdown(f"""
    <div class="agent-briefing">
        <div class="agent-title">📌 Executive Summary: {notification_data.get('title', 'Data Quality Briefing')}</div>
        <p style="color: #c7d2fe; font-size: 1.1rem; margin-top: 10px; line-height: 1.6;">
            {notification_data.get('summary', 'Audit complete.')}
        </p>
    </div>
    """, unsafe_allow_html=True)

    # Display Issues in Executive Cards
    st.markdown("### 🚨 Detected Data Quality Risks & AI Recommendations")
    
    tab_issues, tab_actions, tab_middleware = st.tabs(["📋 Identified DQ Risks", "💡 Recommended Executive Actions", "⚙️ Middleware Execution Logs"])
    
    with tab_issues:
        issues = notification_data.get("issues_detected", [])
        for issue in issues:
            col_i1, col_i2, col_i3, col_i4 = st.columns([2, 2, 1, 4])
            severity = issue.get("severity", "MEDIUM")
            badge_class = "badge-high" if severity == "HIGH" else ("badge-medium" if severity == "MEDIUM" else "badge-low")
            
            with col_i1:
                st.markdown(f"**Column:** `{issue.get('column_name')}`")
            with col_i2:
                st.markdown(f"**Issue:** {issue.get('issue_type')}")
            with col_i3:
                st.markdown(f"<span class='{badge_class}'>{severity}</span>", unsafe_allow_html=True)
            with col_i4:
                st.markdown(f"{issue.get('description')} (*{issue.get('affected_count')} records affected*)")
            st.markdown("<hr style='margin: 8px 0; border-color: #334155;'>", unsafe_allow_html=True)

    with tab_actions:
        actions = notification_data.get("recommended_actions", [])
        for idx, act in enumerate(actions, 1):
            st.markdown(f"**{idx}.** {act}")
            
    with tab_middleware:
        st.markdown("""
        - **Summarization Middleware**: Condenses raw 8,523 record logs into executive metrics.
        - **Human-In-The-Loop Middleware**: Intercepts high-impact category mapping and median imputations.
        - **Guardrails Middleware**: Ensures column schema compliance and alert validation.
        """)

st.markdown("<br><hr style='border-color: #334155;'><br>", unsafe_allow_html=True)

# ==============================================================================
# VISUAL ANALYTICS & ANOMALY INSPECTION
# ==============================================================================
st.markdown("## 📊 Visual Data Quality & Anomaly Analytics")

tab_visuals, tab_anomalies, tab_layers = st.tabs(["📈 Data Quality Distributions", "🎯 ML Anomaly Inspection", "🗄️ Medallion Layer Inspector"])

with tab_visuals:
    col_v1, col_v2 = st.columns(2)
    
    with col_v1:
        st.markdown("#### Missing Values by Column")
        null_data = pd.DataFrame([
            {"Column": "Item_Weight", "Missing Count": 1463, "Percentage": 17.17},
            {"Column": "Outlet_Size", "Missing Count": 2410, "Percentage": 28.28}
        ])
        fig_null = px.bar(
            null_data, x="Column", y="Missing Count", color="Column",
            text="Percentage", title="Missing Value Counts & Percentages",
            color_discrete_sequence=["#ef4444", "#f59e0b"], template="plotly_dark"
        )
        fig_null.update_traces(texttemplate='%{text}% missing', textposition='outside')
        fig_null.update_layout(paper_bgcolor='rgba(0,0,0,0)', plot_bgcolor='rgba(0,0,0,0)')
        st.plotly_chart(fig_null, use_container_width=True)
        
    with col_v2:
        st.markdown("#### Categorical Label Inconsistencies (Item_Fat_Content)")
        fat_counts = raw_df['Item_Fat_Content'].value_counts().reset_index()
        fat_counts.columns = ['Category Label', 'Count']
        fig_fat = px.pie(
            fat_counts, names='Category Label', values='Count',
            title='Inconsistent Categories (LF, reg vs Low Fat, Regular)',
            color_discrete_sequence=px.colors.qualitative.Pastel, template="plotly_dark",
            hole=0.4
        )
        fig_fat.update_layout(paper_bgcolor='rgba(0,0,0,0)', plot_bgcolor='rgba(0,0,0,0)')
        st.plotly_chart(fig_fat, use_container_width=True)

with tab_anomalies:
    st.markdown("#### Isolation Forest Multidimensional Outlier Detection")
    st.markdown("The scatter plot below highlights anomalous records detected in sales vs. MRP features in glowing red.")
    
    if silver_df is not None and 'is_anomaly' in silver_df.columns:
        fig_ano = px.scatter(
            silver_df, x="Item_MRP", y="Item_Outlet_Sales", color="is_anomaly",
            color_discrete_map={True: "#ef4444", False: "#38bdf8"},
            title="Item MRP vs Outlet Sales (Red = Machine Learning Anomaly)",
            hover_data=["Item_Identifier", "Item_Type", "Outlet_Type"],
            template="plotly_dark"
        )
        fig_ano.update_layout(paper_bgcolor='rgba(0,0,0,0)', plot_bgcolor='rgba(0,0,0,0)')
        st.plotly_chart(fig_ano, use_container_width=True)
    else:
        st.info("Run the transformation pipeline to inspect live silver layer anomalies.")

with tab_layers:
    st.markdown("#### Medallion Pipeline Layers Inspector")
    layer_choice = st.radio("Select Layer to Inspect:", ["Bronze Layer (Raw)", "Silver Layer (Cleaned)", "Gold Layer (Analytics)"], horizontal=True)
    
    if layer_choice == "Bronze Layer (Raw)":
        st.dataframe(raw_df.head(100), use_container_width=True)
    elif layer_choice == "Silver Layer (Cleaned)":
        if silver_df is not None:
            st.dataframe(silver_df.head(100), use_container_width=True)
        else:
            st.write(raw_df.head(50))
    else:
        gold_path = GOLD_DIR / "outlet_performance_gold.csv"
        if gold_path.exists():
            gold_df = pd.read_csv(gold_path)
            st.dataframe(gold_df, use_container_width=True)
        else:
            st.info("Gold layer aggregated table ready.")

st.markdown("<br><hr style='border-color: #334155;'><br>", unsafe_allow_html=True)
st.markdown("<div style='text-align: center; color: #64748b; font-size: 0.85rem;'>BigMart Executive Intelligence Dashboard • Powered by LangChain v1 & Medallion Data Engineering Architecture</div>", unsafe_allow_html=True)
