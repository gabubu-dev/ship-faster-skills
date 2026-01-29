"""Overview page for demo-dashboard"""

import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go

st.set_page_config(page_title="Overview - demo-dashboard", page_icon="📈")

st.title("📈 Overview")


# Load data
@st.cache_data
def load_data():
    return pd.read_csv("sample_data.csv")

df = load_data()

# Display data
st.subheader("Data Overview")
st.dataframe(df.head(50), use_container_width=True)

# Visualizations
st.subheader("Visualizations")
col1, col2 = st.columns(2)

with col1:
    # Example chart 1
    fig1 = px.histogram(df, x=df.columns[0], title="Distribution")
    st.plotly_chart(fig1, use_container_width=True)

with col2:
    # Example chart 2
    if len(df.columns) > 1:
        fig2 = px.scatter(df, x=df.columns[0], y=df.columns[1], title="Correlation")
        st.plotly_chart(fig2, use_container_width=True)
    else:
        st.info("Add more columns for scatter plot")


    # Export functionality
    st.subheader("Export Data")
    col1, col2 = st.columns(2)
    with col1:
        if st.button("📥 Download CSV"):
            csv = df.to_csv(index=False)
            st.download_button(
                label="Download",
                data=csv,
                file_name="data_export.csv",
                mime="text/csv",
            )
    with col2:
        if st.button("📊 Generate Report"):
            st.info("Report generation feature - customize as needed!")


# Custom analysis section
st.subheader("Custom Analysis")
with st.expander("Add your custom analysis here"):
    st.markdown("""
    This is a placeholder for your custom analysis code.
    
    ```python
    # Example: Custom aggregation
    summary = df.groupby('category').agg({
        'value': ['mean', 'sum', 'count']
    })
    st.write(summary)
    ```
    """)
