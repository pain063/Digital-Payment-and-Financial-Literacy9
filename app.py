import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import os

st.set_page_config(
    page_title="Financial Literacy Dashboard",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS to match a polished dashboard aesthetic
st.markdown('''
    <style>
    .main {
        background-color: #f4f6f9;
    }
    .metric-card {
        background-color: #ffffff;
        padding: 20px;
        border-radius: 12px;
        box-shadow: 0 4px 12px rgba(0, 0, 0, 0.05);
        text-align: center;
        border: 1px solid #eef2f6;
    }
    .metric-value {
        font-size: 30px;
        font-weight: 700;
        color: #1a365d;
    }
    .metric-label {
        font-size: 14px;
        color: #64748b;
        margin-top: 4px;
        font-weight: 500;
    }
    </style>
''', unsafe_allow_html=True)

st.title("📊 Premium Financial Literacy Survey Dashboard")
st.markdown("An advanced interactive visual analyzer evaluating digital payment, banking, financial discipline, and financial literacy behavior across 2,500 targets.")

# Sidebar
st.sidebar.header("📁 Data Configuration")
uploaded_file = st.sidebar.file_uploader("Upload survey CSV (Optional: defaults to cleaned_survey_data.csv)", type=["csv"])

default_path = '/content/drive/MyDrive/FL/synthetic_dataset_2500.csv'

# Load Data
if uploaded_file is not None:
    df_processed = pd.read_csv(uploaded_file)
    st.sidebar.success("Using uploaded CSV file!")
elif os.path.exists(default_path):
    df_processed = pd.read_csv(default_path)
    st.sidebar.info("Using loaded dataset from Drive (2,500 records overview)")
else:
    # Fallback to local cleaned file if available
    fallback_path = '/content/drive/MyDrive/FL/cleaned_survey_data.csv'
    if os.path.exists(fallback_path):
        df_processed = pd.read_csv(fallback_path)
        st.sidebar.info("Using processed survey dataset from Drive")
    else:
        st.sidebar.warning("Default dataset not found in Google Drive. Please upload data via sidebar.")
        st.stop()

# Recalculate domain scores if missing
score_cols = ['DP_Score', 'IB_Score', 'FD_Score', 'DFL_Score']
question_cols = [col for col in df_processed.columns if col.startswith(('dp_q', 'ib_q', 'fd_q', 'dfl_q'))]

if 'DP_Score' not in df_processed.columns:
    dp_cols = [c for c in question_cols if c.startswith('dp_q')]
    ib_cols = [c for c in question_cols if c.startswith('ib_q')]
    fd_cols = [c for c in question_cols if c.startswith('fd_q')]
    dfl_cols = [c for c in question_cols if c.startswith('dfl_q')]
    df_processed['DP_Score'] = df_processed[dp_cols].mean(axis=1)
    df_processed['IB_Score'] = df_processed[ib_cols].mean(axis=1)
    df_processed['FD_Score'] = df_processed[fd_cols].mean(axis=1)
    df_processed['DFL_Score'] = df_processed[dfl_cols].mean(axis=1)
    df_processed['Overall_Score'] = df_processed[score_cols].mean(axis=1)

# Top metrics overview
col_m1, col_m2, col_m3, col_m4 = st.columns(4)
with col_m1:
    st.markdown('<div class="metric-card"><div class="metric-value">2,500</div><div class="metric-label">Total Target Audience</div></div>', unsafe_allow_html=True)
with col_m2:
    st.markdown(f'<div class="metric-card"><div class="metric-value">{len(df_processed)}</div><div class="metric-label">Analyzed Sample Rows</div></div>', unsafe_allow_html=True)
with col_m3:
    st.markdown(f'<div class="metric-card"><div class="metric-value">{df_processed["Overall_Score"].mean():.2f} / 5.0</div><div class="metric-label">Overall Score Average</div></div>', unsafe_allow_html=True)
with col_m4:
    st.markdown('<div class="metric-card"><div class="metric-value">4 Domains</div><div class="metric-label">DP, IB, FD, DFL Indices</div></div>', unsafe_allow_html=True)

st.write("")

# Tab layout for beautiful categorization of views
tab1, tab2, tab3, tab4 = st.tabs(["📊 Demographics Analyzer", "📈 Domain Benchmarks", "📝 Detailed Surveys", "🔗 Inter-variable Correlation"])

with tab1:
    st.subheader("Demographics Overview")
    c1, c2 = st.columns(2)

    with c1:
        fig_gender = px.pie(df_processed, names='Gender', hole=0.4, title='Gender Allocation',
                            color_discrete_sequence=px.colors.qualitative.Pastel)
        fig_gender.update_layout(legend=dict(orientation="h", yanchor="bottom", y=-0.1, xanchor="center", x=0.5))
        st.plotly_chart(fig_gender, use_container_width=True)

    with c2:
        fig_edu = px.bar(df_processed['Educational_Level'].value_counts().reset_index(),
                         x='Educational_Level', y='count', color='Educational_Level',
                         title='Education Levels Representation', text_auto=True,
                         color_discrete_sequence=px.colors.qualitative.Safe)
        st.plotly_chart(fig_edu, use_container_width=True)

    st.subheader("Income Allocation Bar Chart")
    fig_inc = px.bar(df_processed['Monthly_Allowance_Income'].value_counts().reset_index(),
                     x='Monthly_Allowance_Income', y='count', color='Monthly_Allowance_Income',
                     title='Monthly Allowance or Income Classes')
    st.plotly_chart(fig_inc, use_container_width=True)

with tab2:
    st.subheader("Financial Domains & Benchmarks")

    domain_means = df_processed[score_cols].mean().reset_index()
    domain_means.columns = ['Domain', 'Average Score']
    fig_dom = px.bar(domain_means, x='Domain', y='Average Score', color='Domain', text_auto='.2f',
                     color_discrete_sequence=px.colors.sequential.Tealgrn,
                     title='Average Performance Index per Financial Domain')
    st.plotly_chart(fig_dom, use_container_width=True)

    st.subheader("Cross Demographics Performance Breakdown")
    select_demo = st.selectbox("Choose Demographic Group:", ['Gender', 'Educational_Level', 'Monthly_Allowance_Income'])
    group_data = df_processed.groupby(select_demo)[score_cols].mean().reset_index()
    fig_group = px.bar(group_data, x=select_demo, y=score_cols, barmode='group',
                       title=f'Comparison of Domain Mean Scores Across {select_demo}',
                       color_discrete_sequence=px.colors.qualitative.Bold)
    st.plotly_chart(fig_group, use_container_width=True)

with tab3:
    st.subheader("Question-Wise Distribution and Individual Metric Scores")
    q_avg = df_processed[question_cols].mean().reset_index()
    q_avg.columns = ['Survey Question', 'Mean Level of Agreement']
    fig_q = px.line(q_avg, x='Survey Question', y='Mean Level of Agreement', markers=True,
                    title='Index Variation Across Question Items')
    st.plotly_chart(fig_q, use_container_width=True)

    with st.expander("Preview All Sample Rows"):
        st.dataframe(df_processed)

with tab4:
    st.subheader("Inter-Domain & Question Correlation Matrix")
    corr = df_processed[score_cols + ['Overall_Score']].corr()
    fig_corr = px.imshow(corr, text_auto='.2f', color_continuous_scale='Bluyl',
                         title='Financial Metrics Connection Hotspots (Pearson Correlation)')
    st.plotly_chart(fig_corr, use_container_width=True)
