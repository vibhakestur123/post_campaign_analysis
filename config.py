"""
Configuration file for Campaign Analysis Chatbot
Contains all environment variables and settings
"""
import os
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Anthropic Configuration
ANTHROPIC_API_KEY = os.getenv("ANTHROPIC_API_KEY")
ANTHROPIC_MODEL = os.getenv("ANTHROPIC_MODEL", "claude-3-5-sonnet-20241022")
if not ANTHROPIC_API_KEY:
    raise ValueError("ANTHROPIC_API_KEY environment variable is required")

# LangSmith Configuration (Optional)
LANGSMITH_API_KEY = os.getenv("LANGSMITH_API_KEY")

# Databricks Configuration
DATABRICKS_SERVER_HOSTNAME = os.getenv("DATABRICKS_SERVER_HOSTNAME")
DATABRICKS_HTTP_PATH = os.getenv("DATABRICKS_HTTP_PATH")
DATABRICKS_ACCESS_TOKEN = os.getenv("DATABRICKS_ACCESS_TOKEN")

# Validate required Databricks configuration
if not all([DATABRICKS_SERVER_HOSTNAME, DATABRICKS_HTTP_PATH, DATABRICKS_ACCESS_TOKEN]):
    raise ValueError("Missing required Databricks configuration. Please set DATABRICKS_SERVER_HOSTNAME, DATABRICKS_HTTP_PATH, and DATABRICKS_ACCESS_TOKEN environment variables.")
DATABRICKS_CATALOG = os.getenv("DATABRICKS_CATALOG", "campaign")
DATABRICKS_SCHEMA = os.getenv("DATABRICKS_SCHEMA", "gold")

# Database Tables
TABLES = {
    "delivery": f"{DATABRICKS_CATALOG}.{DATABRICKS_SCHEMA}.delivery",
    "pacing": f"{DATABRICKS_CATALOG}.{DATABRICKS_SCHEMA}.pacing", 
    "target_demo": f"{DATABRICKS_CATALOG}.{DATABRICKS_SCHEMA}.target_demo",
    "chat_history": f"{DATABRICKS_CATALOG}.{DATABRICKS_SCHEMA}.chat_history"
}

# Redis Configuration (Optional - for session management)
REDIS_HOST = os.getenv("REDIS_HOST", "localhost")
REDIS_PORT = int(os.getenv("REDIS_PORT", "6379"))
REDIS_PASSWORD = os.getenv("REDIS_PASSWORD", "")
REDIS_DB = int(os.getenv("REDIS_DB", "0"))
SESSION_TIMEOUT = int(os.getenv("SESSION_TIMEOUT", "3600"))

# Streamlit Configuration
STREAMLIT_SERVER_PORT = int(os.getenv("STREAMLIT_SERVER_PORT", "8501"))
STREAMLIT_SERVER_ADDRESS = os.getenv("STREAMLIT_SERVER_ADDRESS", "localhost")

# Chat Configuration
CHAT_HISTORY_LIMIT = int(os.getenv("CHAT_HISTORY_LIMIT", "50"))

# Application Settings
APP_TITLE = os.getenv("APP_TITLE", "Campaign Analysis Chatbot")
CONVERSATION_MEMORY_LIMIT = int(os.getenv("CONVERSATION_MEMORY_LIMIT", "5"))
MAX_QUERY_RESULTS = int(os.getenv("MAX_QUERY_RESULTS", "1000"))
SESSION_TIMEOUT_MINUTES = int(os.getenv("SESSION_TIMEOUT_MINUTES", "30"))

# Streamlit Configuration
STREAMLIT_CONFIG = {
    "page_title": APP_TITLE,
    "page_icon": "📊",
    "layout": "wide",
    "initial_sidebar_state": "expanded"
}

# LangGraph Configuration
LANGGRAPH_CONFIG = {
    "checkpointer": "memory",
    "debug": True
}

# Consent Configuration
CONSENT_CONFIG = {
    "sensitive_columns": ["revenue", "cost", "spend", "budget", "profit", "margin"],
    "auto_approve_threshold": 3,  # Auto-approve after 3 consistent approvals
    "consent_timeout": 300  # 5 minutes
}

# Performance Configuration
PERFORMANCE_CONFIG = {
    "query_timeout": 30,  # seconds
    "cache_ttl": 300,  # 5 minutes
    "max_query_complexity": 5  # 1-10 scale
}




