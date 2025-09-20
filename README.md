# 📊 Campaign Analysis Chatbot

An intelligent AI-powered chatbot for post-campaign analysis using natural language queries, built with Streamlit, LangGraph, Claude, and Databricks.

## 🚀 Features

- **Natural Language Queries**: Convert natural language to SQL queries
- **Multi-Agent System**: Specialized agents for different tasks
- **Redis Session Management**: Stateful chat with conversation history
- **Consent Management**: User consent tracking for data access
- **JSON Report Generation**: Structured reports using templates
- **Chart Conversion**: Transform between different chart types
- **Professional UI**: Modern, responsive Streamlit interface

## 🏗️ Architecture

### Tech Stack
- **Frontend**: Streamlit
- **AI Framework**: LangGraph
- **LLM**: Claude (Anthropic)
- **Database**: Databricks
- **Session Storage**: Redis
- **Language**: Python

### Multi-Agent System
- **Query Agent**: Converts natural language to SQL
- **Report Agent**: Generates structured JSON reports
- **Chart Agent**: Handles chart type conversions
- **Consent Agent**: Manages data access permissions

## 📁 Project Structure

```
PostAnalysis_Campaign/
├── src/
│   ├── agents/           # LangGraph agents
│   ├── database/         # Databricks integration
│   ├── session/          # Redis session management
│   ├── templates/        # JSON templates
│   ├── ui/              # Streamlit UI components
│   ├── utils/           # Utility functions
│   └── langgraph/       # LangGraph workflows
├── data/                # CSV data files
├── templates/           # Report templates
├── tests/              # Test files
├── config.py           # Configuration
├── main.py             # Application entry point
└── run_app.py          # Streamlit runner
```

## 🛠️ Installation

### Prerequisites
- Python 3.8+
- Redis server
- Databricks account with SQL warehouse

### Setup

1. **Clone and navigate to project**
   ```bash
   cd PostAnalysis_Campaign
   ```

2. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

3. **Set up environment variables**
   
   Create a `.env` file in the project root with your credentials:
   ```bash
   # Create .env file
   touch .env
   
   # Add your credentials to .env file
   echo "ANTHROPIC_API_KEY=your_anthropic_api_key_here" >> .env
   echo "DATABRICKS_SERVER_HOSTNAME=your_databricks_server_hostname" >> .env
   echo "DATABRICKS_HTTP_PATH=/sql/1.0/warehouses/your_warehouse_id" >> .env
   echo "DATABRICKS_ACCESS_TOKEN=your_databricks_access_token" >> .env
   echo "DATABRICKS_CATALOG=campaign" >> .env
   echo "DATABRICKS_SCHEMA=gold" >> .env
   ```

4. **Start Redis server**
   ```bash
   redis-server
   ```

5. **Run the application**
   ```bash
   python run_app.py
   ```

## 🔧 Configuration

### Environment Variables

```env
# Anthropic API
ANTHROPIC_API_KEY=your_anthropic_api_key

# Databricks
DATABRICKS_SERVER_HOSTNAME=your_databricks_hostname
DATABRICKS_HTTP_PATH=your_http_path
DATABRICKS_ACCESS_TOKEN=your_access_token
DATABRICKS_CATALOG=campaign
DATABRICKS_SCHEMA=gold

# Redis
REDIS_HOST=localhost
REDIS_PORT=6379
REDIS_PASSWORD=
REDIS_DB=0

# Session
SESSION_TIMEOUT=3600
CHAT_HISTORY_LIMIT=50
CONVERSATION_SUMMARY_LIMIT=5
```

## 💡 Usage Examples

### Basic Queries
- "Show my campaigns" → Raw data table
- "Top 5 campaigns by revenue" → SQL query + results
- "Campaigns with delivery rate > 80%" → Filtered results

### Report Generation
- "Generate campaign report" → JSON report using template
- "Create Q3 performance report" → Custom report with filters

### Chart Operations
- "Convert this bar chart to pie chart" → Chart type conversion
- "Show device performance as line chart" → Visualization change

## 🔒 Consent Management

The system includes a comprehensive consent management system:

- **Public Data**: Campaign names, basic metrics (auto-approved)
- **Sensitive Data**: Revenue, costs, profit margins (requires consent)
- **Personal Data**: User-specific campaign data (explicit consent)

## 📊 Data Schema

### Tables
1. **delivery**: Campaign delivery data
2. **pacing**: Campaign pacing information
3. **target_demo**: Demographic targeting data

## 🧪 Testing

```bash
# Run tests
python -m pytest tests/

# Test specific components
python -m pytest tests/test_agents.py
python -m pytest tests/test_database.py
python -m pytest tests/test_redis.py
```

## 🚀 Development

### Adding New Agents
1. Create agent class in `src/agents/`
2. Implement required methods
3. Add to LangGraph workflow
4. Update UI components

### Adding New Query Types
1. Update query templates in `query_agent.py`
2. Add validation rules
3. Test with sample queries

## 📝 License

This project is licensed under the MIT License.

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests
5. Submit a pull request

## 📞 Support

For support and questions, please contact the development team.

---

**Built with ❤️ for intelligent campaign analysis**

