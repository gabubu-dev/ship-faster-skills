"""Streamlit Dashboard Skill - Data visualization and internal tools."""

from pathlib import Path
from typing import Dict, Any

from ship_faster.core.skill import Skill, SkillConfig, SkillOption


class DashboardSkill(Skill):
    """Streamlit dashboard for data visualization."""
    
    name = "dashboard"
    description = "Streamlit data visualization dashboard"
    version = "1.0.0"
    
    options = [
        SkillOption("port", "int", "Port to run the dashboard on", default=8501),
        SkillOption("data_source", "choice", "Primary data source", default="csv", choices=["csv", "postgres", "bigquery", "api"]),
        SkillOption("with_export", "bool", "Include data export functionality", default=True),
        SkillOption("with_auth", "bool", "Enable authentication", default=False),
        SkillOption("pages", "str", "Comma-separated list of dashboard pages", default="Overview,Details"),
    ]
    
    def __init__(self, config: SkillConfig):
        super().__init__(config)
        self.port = self.get_option("port", 8501)
        self.data_source = self.get_option("data_source", "csv")
        self.with_export = self.get_option("with_export", True)
        self.with_auth = self.get_option("with_auth", False)
        self.pages = [p.strip() for p in self.get_option("pages", "Overview,Details").split(",")]
    
    def generate(self, output_dir: Path) -> None:
        """Generate the dashboard project."""
        app_dir = output_dir / "app"
        app_dir.mkdir()
        
        pages_dir = app_dir / "pages"
        pages_dir.mkdir()
        
        utils_dir = app_dir / "utils"
        utils_dir.mkdir()
        
        # Main app
        main_app = self._generate_main_app()
        (app_dir / "main.py").write_text(main_app)
        
        # Generate pages
        for i, page in enumerate(self.pages):
            page_content = self._generate_page(page, i == 0)
            (pages_dir / f"{i:02d}_{page.lower()}.py").write_text(page_content)
        
        # Utils
        data_utils = self._generate_data_utils()
        (utils_dir / "__init__.py").write_text("")
        (utils_dir / "data.py").write_text(data_utils)
        
        if self.with_auth:
            auth_utils = self._generate_auth_utils()
            (utils_dir / "auth.py").write_text(auth_utils)
        
        # Config
        streamlit_config = self._generate_streamlit_config()
        config_dir = output_dir / ".streamlit"
        config_dir.mkdir()
        (config_dir / "config.toml").write_text(streamlit_config)
        
        secrets = self._generate_secrets()
        (config_dir / "secrets.toml").write_text(secrets)
        
        # Requirements
        requirements = self._generate_requirements()
        (output_dir / "requirements.txt").write_text(requirements)
        
        # Dockerfile
        dockerfile = self._generate_dockerfile()
        (output_dir / "Dockerfile").write_text(dockerfile)
        
        # Sample data
        sample_data = self._generate_sample_data()
        (output_dir / "sample_data.csv").write_text(sample_data)
        
        # README
        readme = self._generate_readme()
        (output_dir / "README.md").write_text(readme)
    
    def _generate_main_app(self) -> str:
        auth_code = ""
        if self.with_auth:
            auth_code = '''
# Check authentication
if not check_password():
    st.stop()
'''
        
        return f'''"""{self.project_name} - Main Dashboard"""

import streamlit as st

st.set_page_config(
    page_title="{self.project_name}",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded",
)

# Custom CSS
st.markdown("""
<style>
    .main-header {{
        font-size: 2.5rem;
        font-weight: 700;
        color: #6366f1;
    }}
    .metric-card {{
        background: #f8fafc;
        padding: 1rem;
        border-radius: 0.5rem;
        border: 1px solid #e2e8f0;
    }}
</style>
""", unsafe_allow_html=True)

{"from utils.auth import check_password" if self.with_auth else ""}
{auth_code}

# Sidebar
with st.sidebar:
    st.title("📊 {self.project_name}")
    st.markdown("---")
    
    # Navigation info
    st.info("Use the sidebar to navigate between pages.")
    
    # Settings
    st.subheader("Settings")
    theme = st.selectbox("Theme", ["Light", "Dark"])
    
    st.markdown("---")
    st.caption("Built with Ship-Faster 🚀")

# Main content
st.markdown('<p class="main-header">Welcome to {self.project_name}</p>', unsafe_allow_html=True)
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
'''
    
    def _generate_page(self, page_name: str, is_first: bool) -> str:
        export_code = ""
        if self.with_export:
            export_code = '''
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
'''
        
        data_source_code = ""
        if self.data_source == "csv":
            data_source_code = '''
# Load data
@st.cache_data
def load_data():
    return pd.read_csv("sample_data.csv")

df = load_data()
'''
        elif self.data_source == "postgres":
            data_source_code = '''
# Load from PostgreSQL
@st.cache_data(ttl=600)
def load_data():
    import psycopg2
    conn = psycopg2.connect(st.secrets["postgres"]["url"])
    return pd.read_sql("SELECT * FROM your_table", conn)

df = load_data()
'''
        elif self.data_source == "bigquery":
            data_source_code = '''
# Load from BigQuery
@st.cache_data(ttl=600)
def load_data():
    from google.cloud import bigquery
    client = bigquery.Client()
    query = "SELECT * FROM `project.dataset.table`"
    return client.query(query).to_dataframe()

df = load_data()
'''
        else:  # api
            data_source_code = '''
# Load from API
@st.cache_data(ttl=300)
def load_data():
    import requests
    response = requests.get(st.secrets["api"]["url"])
    return pd.DataFrame(response.json())

df = load_data()
'''
        
        return f'''"""{page_name} page for {self.project_name}"""

import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go

st.set_page_config(page_title="{page_name} - {self.project_name}", page_icon="📈")

st.title("📈 {page_name}")

{data_source_code}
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

{export_code}

# Custom analysis section
st.subheader("Custom Analysis")
with st.expander("Add your custom analysis here"):
    st.markdown("""
    This is a placeholder for your custom analysis code.
    
    ```python
    # Example: Custom aggregation
    summary = df.groupby('category').agg({{
        'value': ['mean', 'sum', 'count']
    }})
    st.write(summary)
    ```
    """)
'''
    
    def _generate_data_utils(self) -> str:
        return f'''"""Data utilities for {self.project_name}."""

import pandas as pd
import streamlit as st

{"import psycopg2" if self.data_source == "postgres" else ""}
{"from google.cloud import bigquery" if self.data_source == "bigquery" else ""}
{"import requests" if self.data_source == "api" else ""}


def load_data(source: str = "{self.data_source}") -> pd.DataFrame:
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
            headers=st.secrets["api"].get("headers", {{}})
        )
        return pd.DataFrame(response.json())
    
    else:
        raise ValueError(f"Unknown data source: {{source}}")


def process_data(df: pd.DataFrame) -> pd.DataFrame:
    """Process and clean the data."""
    # Add your data processing logic here
    df = df.dropna()
    return df


def get_summary_stats(df: pd.DataFrame) -> dict:
    """Get summary statistics for the data."""
    return {{
        "rows": len(df),
        "columns": len(df.columns),
        "memory_mb": df.memory_usage(deep=True).sum() / 1024 / 1024,
    }}
'''
    
    def _generate_auth_utils(self) -> str:
        return '''"""Authentication utilities."""

import streamlit as st
import hmac


def check_password() -> bool:
    """Returns `True` if the user had the correct password."""
    def password_entered():
        if hmac.compare_digest(st.session_state["password"], st.secrets["password"]):
            st.session_state["password_correct"] = True
            del st.session_state["password"]
        else:
            st.session_state["password_correct"] = False

    if st.session_state.get("password_correct", False):
        return True

    st.text_input(
        "Password", type="password", on_change=password_entered, key="password"
    )
    if "password_correct" in st.session_state:
        st.error("😕 Password incorrect")
    return False
'''
    
    def _generate_streamlit_config(self) -> str:
        return '''[theme]
primaryColor = "#6366f1"
backgroundColor = "#ffffff"
secondaryBackgroundColor = "#f8fafc"
textColor = "#1e293b"
font = "sans serif"

[server]
headless = true
enableCORS = false
enableXsrfProtection = true

[browser]
gatherUsageStats = false
'''
    
    def _generate_secrets(self) -> str:
        secrets = '''# Streamlit secrets
# Copy values from .env or set in Streamlit Cloud dashboard

'''
        if self.data_source == "postgres":
            secrets += '''[postgres]
url = "postgresql://user:pass@localhost:5432/db"

'''
        elif self.data_source == "bigquery":
            secrets += '''[bigquery]
project = "your-project"
query = "SELECT * FROM dataset.table LIMIT 1000"

'''
        elif self.data_source == "api":
            secrets += '''[api]
url = "https://api.example.com/data"
key = "your-api-key"

'''
        
        if self.with_auth:
            secrets += '''# Authentication
password = "your-secure-password"
'''
        
        return secrets
    
    def _generate_requirements(self) -> str:
        deps = [
            "streamlit>=1.28.0",
            "pandas>=2.0.0",
            "plotly>=5.18.0",
            "numpy>=1.24.0",
        ]
        
        if self.data_source == "postgres":
            deps.append("psycopg2-binary>=2.9.0")
        elif self.data_source == "bigquery":
            deps.append("google-cloud-bigquery>=3.12.0")
        elif self.data_source == "api":
            deps.append("requests>=2.31.0")
        
        return "\n".join(deps) + "\n"
    
    def _generate_dockerfile(self) -> str:
        return f'''FROM python:3.11-slim

WORKDIR /app

# Install dependencies
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy app
COPY . .

# Create non-root user
RUN useradd -m appuser && chown -R appuser:appuser /app
USER appuser

EXPOSE {self.port}

CMD ["streamlit", "run", "app/main.py", "--server.port={self.port}", "--server.address=0.0.0.0"]
'''
    
    def _generate_sample_data(self) -> str:
        import random
        rows = []
        rows.append("id,name,category,value,date,score")
        categories = ["A", "B", "C", "D"]
        names = ["Alpha", "Beta", "Gamma", "Delta", "Epsilon", "Zeta", "Eta", "Theta"]
        
        for i in range(1, 101):
            name = random.choice(names)
            cat = random.choice(categories)
            value = round(random.uniform(10, 1000), 2)
            date = f"2025-{random.randint(1,12):02d}-{random.randint(1,28):02d}"
            score = random.randint(0, 100)
            rows.append(f"{i},{name},{cat},{value},{date},{score}")
        
        return "\n".join(rows)
    
    def _generate_readme(self) -> str:
        return f'''# {self.project_name}

A Streamlit dashboard generated with Ship-Faster.

## Quick Start

```bash
# Install dependencies
pip install -r requirements.txt

# Run locally
streamlit run app/main.py
```

## Deploy

### Streamlit Cloud
1. Push to GitHub
2. Connect repo at [share.streamlit.io](https://share.streamlit.io)
3. Add secrets in the dashboard

### Railway
```bash
ship deploy railway
```

### Docker
```bash
docker build -t {self.project_name} .
docker run -p {self.port}:{self.port} {self.project_name}
```

## Project Structure

```
.
├── app/
│   ├── main.py           # Main entry point
│   ├── pages/            # Dashboard pages
│   └── utils/            # Helper functions
├── .streamlit/
│   ├── config.toml       # Streamlit config
│   └── secrets.toml      # Secrets (don't commit!)
├── requirements.txt
├── Dockerfile
└── sample_data.csv
```

## Customization

- Edit `app/main.py` for the home page
- Add pages to `app/pages/`
- Update `app/utils/data.py` for your data source
- Modify `.streamlit/config.toml` for theming
'''
    
    def get_deploy_configs(self) -> Dict[str, str]:
        """Return deployment configurations."""
        configs = {}
        
        # Railway
        configs["railway"] = f'''[build]
builder = "DOCKERFILE"
dockerfilePath = "Dockerfile"

[deploy]
startCommand = "streamlit run app/main.py --server.port={self.port} --server.address=0.0.0.0"
restartPolicyType = "on_failure"
restartPolicyMaxRetries = 3
'''
        
        # Streamlit Cloud (no config file needed, just secrets)
        configs["streamlit"] = f'''# Deploy to Streamlit Cloud
# 1. Push to GitHub
# 2. Visit https://share.streamlit.io
# 3. Connect your repository
# 4. Set secrets in the dashboard

# Required secrets:
'''
        if self.data_source == "postgres":
            configs["streamlit"] += "# - postgres.url\n"
        elif self.data_source == "bigquery":
            configs["streamlit"] += "# - bigquery.project\n# - bigquery.query\n"
        elif self.data_source == "api":
            configs["streamlit"] += "# - api.url\n# - api.key\n"
        
        # Fly.io
        configs["fly"] = f'''app = "{self.project_name.replace('_', '-')}"
primary_region = "iad"

[build]
  dockerfile = "Dockerfile"

[http_service]
  internal_port = {self.port}
  force_https = true
  auto_stop_machines = true
  auto_start_machines = true
  min_machines_running = 0

[[vm]]
  cpu_kind = "shared"
  cpus = 1
  memory_mb = 512
'''
        
        return configs
