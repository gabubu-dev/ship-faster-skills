"""demo-dashboard - Main Dashboard"""

import streamlit as st

st.set_page_config(
    page_title="demo-dashboard",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded",
)

# Custom CSS
st.markdown("""
<style>
    .main-header {
        font-size: 2.5rem;
        font-weight: 700;
        color: #6366f1;
    }
    .metric-card {
        background: #f8fafc;
        padding: 1rem;
        border-radius: 0.5rem;
        border: 1px solid #e2e8f0;
    }
</style>
""", unsafe_allow_html=True)




# Sidebar
with st.sidebar:
    st.title("📊 demo-dashboard")
    st.markdown("---")
    
    # Navigation info
    st.info("Use the sidebar to navigate between pages.")
    
    # Settings
    st.subheader("Settings")
    theme = st.selectbox("Theme", ["Light", "Dark"])
    
    st.markdown("---")
    st.caption("Built with Ship-Faster 🚀")

# Main content
st.markdown('<p class="main-header">Welcome to demo-dashboard</p>', unsafe_allow_html=True)
st.markdown("Use the sidebar to explore different sections of the dashboard.")

# Quick stats
st.subheader("Quick Overview")
col1, col2, col3, col4 = st.columns(4)

with col1:
    st.metric("Total Records", "1,234", "+12%")
with col2:
    st.metric("Active Users", "89", "+5%")
with col3:
    st.metric("Avg. Score", "87.5", "-2%")
with col4:
    st.metric("Revenue", "$45.2K", "+18%")

st.markdown("---")

# Getting started
st.subheader("🚀 Getting Started")
st.markdown("""
This dashboard was generated with Ship-Faster. Here are some next steps:

1. **Customize the pages** - Edit files in the `app/pages/` directory
2. **Connect your data** - Update `app/utils/data.py` with your data source
3. **Add visualizations** - Use Plotly, Altair, or Matplotlib for charts
4. **Deploy** - Run `ship deploy railway` or `ship deploy streamlit`

### Data Sources
- CSV files
- PostgreSQL databases
- BigQuery
- REST APIs
""")
