"""Data utilities for demo-dashboard."""

import pandas as pd
import streamlit as st






def load_data(source: str = "csv") -> pd.DataFrame:
    """Load data from the configured source."""
    if source == "csv":
        return pd.read_csv("sample_data.csv")
    
    elif source == "postgres":
        conn = psycopg2.connect(st.secrets["postgres"]["url"])
        return pd.read_sql("SELECT * FROM your_table LIMIT 1000", conn)
    
    elif source == "bigquery":
        client = bigquery.Client()
        query = st.secrets["bigquery"]["query"]
        return client.query(query).to_dataframe()
    
    elif source == "api":
        response = requests.get(
            st.secrets["api"]["url"],
            headers=st.secrets["api"].get("headers", {})
        )
        return pd.DataFrame(response.json())
    
    else:
        raise ValueError(f"Unknown data source: {source}")


def process_data(df: pd.DataFrame) -> pd.DataFrame:
    """Process and clean the data."""
    # Add your data processing logic here
    df = df.dropna()
    return df


def get_summary_stats(df: pd.DataFrame) -> dict:
    """Get summary statistics for the data."""
    return {
        "rows": len(df),
        "columns": len(df.columns),
        "memory_mb": df.memory_usage(deep=True).sum() / 1024 / 1024,
    }
