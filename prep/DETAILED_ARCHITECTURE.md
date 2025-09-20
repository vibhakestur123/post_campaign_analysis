# 🏗️ Campaign Analysis Chatbot - Detailed High-Level Architecture

## 📋 **Executive Summary**

The Campaign Analysis Chatbot is a sophisticated AI-powered business intelligence platform that transforms natural language queries into actionable campaign insights. Built with a modern microservices-inspired architecture, it combines cutting-edge AI technologies with enterprise-grade data processing capabilities.

---

## 🎯 **System Overview**

### **Core Purpose**
- **Input**: Natural language questions about campaign performance
- **Processing**: AI-powered query understanding and SQL generation
- **Output**: Interactive visualizations, reports, and data insights
- **Value**: Democratizes data analysis for non-technical users

### **Key Capabilities**
- Natural Language to SQL conversion
- Real-time data processing from Databricks
- 12 different visualization types
- Stateful conversation management
- Consent-based data access control
- Multi-format report generation

---

## 🏗️ **High-Level Architecture**

```
┌─────────────────────────────────────────────────────────────────────────────────┐
│                                USER INTERFACE LAYER                             │
├─────────────────────────────────────────────────────────────────────────────────┤
│  ┌─────────────────┐    ┌─────────────────┐    ┌─────────────────┐            │
│  │   Streamlit UI  │    │   Consent UI    │    │  Chart Display  │            │
│  │   (Frontend)    │    │   Components    │    │   Components    │            │
│  └─────────────────┘    └─────────────────┘    └─────────────────┘            │
└─────────────────────────────────────────────────────────────────────────────────┘
                                        │
                                        ▼
┌─────────────────────────────────────────────────────────────────────────────────┐
│                              APPLICATION LAYER                                  │
├─────────────────────────────────────────────────────────────────────────────────┤
│  ┌─────────────────┐    ┌─────────────────┐    ┌─────────────────┐            │
│  │  Main App       │    │  Session        │    │  Chat State     │            │
│  │  Controller     │    │  Manager        │    │  Manager        │            │
│  └─────────────────┘    └─────────────────┘    └─────────────────┘            │
└─────────────────────────────────────────────────────────────────────────────────┘
                                        │
                                        ▼
┌─────────────────────────────────────────────────────────────────────────────────┐
│                                AI PROCESSING LAYER                              │
├─────────────────────────────────────────────────────────────────────────────────┤
│  ┌─────────────────┐    ┌─────────────────┐    ┌─────────────────┐            │
│  │  LangGraph      │    │  Query Agent    │    │  Consent        │            │
│  │  Workflow       │    │  (Claude AI)    │    │  Workflow       │            │
│  └─────────────────┘    └─────────────────┘    └─────────────────┘            │
│  ┌─────────────────┐    ┌─────────────────┐    ┌─────────────────┐            │
│  │  Intent         │    │  Query          │    │  Response       │            │
│  │  Classifier     │    │  Generator      │    │  Formatter      │            │
│  └─────────────────┘    └─────────────────┘    └─────────────────┘            │
└─────────────────────────────────────────────────────────────────────────────────┘
                                        │
                                        ▼
┌─────────────────────────────────────────────────────────────────────────────────┐
│                              DATA PROCESSING LAYER                              │
├─────────────────────────────────────────────────────────────────────────────────┤
│  ┌─────────────────┐    ┌─────────────────┐    ┌─────────────────┐            │
│  │  Databricks     │    │  Query          │    │  Data           │            │
│  │  Client         │    │  Executor       │    │  Transformer    │            │
│  └─────────────────┘    └─────────────────┘    └─────────────────┘            │
│  ┌─────────────────┐    ┌─────────────────┐    ┌─────────────────┐            │
│  │  Result         │    │  Column         │    │  Visualization  │            │
│  │  Processor      │    │  Mapper         │    │  Generator      │            │
│  └─────────────────┘    └─────────────────┘    └─────────────────┘            │
└─────────────────────────────────────────────────────────────────────────────────┘
                                        │
                                        ▼
┌─────────────────────────────────────────────────────────────────────────────────┐
│                                DATA STORAGE LAYER                               │
├─────────────────────────────────────────────────────────────────────────────────┤
│  ┌─────────────────┐    ┌─────────────────┐    ┌─────────────────┐            │
│  │  Databricks     │    │  Redis Cache    │    │  Chat History   │            │
│  │  Data Warehouse │    │  (Sessions)     │    │  Storage        │            │
│  └─────────────────┘    └─────────────────┘    └─────────────────┘            │
└─────────────────────────────────────────────────────────────────────────────────┘
```

---

## 🔧 **Detailed Component Architecture**

### **1. User Interface Layer**

#### **Streamlit Frontend** (`app.py`)
- **Technology**: Streamlit (Python web framework)
- **Purpose**: Primary user interface and application controller
- **Key Responsibilities**:
  - User input capture and validation
  - Real-time UI updates and state management
  - Integration with all backend services
  - Error handling and user feedback

```python
class FullCampaignApp:
    def __init__(self):
        # Initialize all components
        self.redis_client = RedisClient()
        self.chat_manager = chat_state_manager
        self.workflow = create_workflow(anthropic_api_key)
        
    def run(self):
        # Main application loop
        self._render_header()
        self._render_sidebar()
        self._render_main_content()
```

#### **UI Components**
- **Consent UI** (`src/ui/consent_ui.py`): Handles data access permission requests
- **Chart Display**: Dynamic visualization rendering
- **Chat Interface**: Conversational UI with history

### **2. AI Processing Layer**

#### **LangGraph Workflow Engine** (`src/langgraph/workflow.py`)
- **Technology**: LangGraph + LangChain + Claude AI
- **Purpose**: Orchestrates the complete AI processing pipeline
- **Workflow Steps**:

```python
def process_query(self, user_input: str, session_id: str) -> Dict[str, Any]:
    # Step 1: Intent Classification
    state = self.nodes.intent_classifier_node(state)
    
    # Step 2: Consent Check (for data queries)
    if intent in data_intents:
        state = self.nodes.consent_check_node(state)
    
    # Step 3: Query Generation
    state = self.nodes.query_generation_node(state)
    
    # Step 4: Response Formatting
    state = self.nodes.response_formatter_node(state)
```

#### **Query Agent** (`src/agents/query_agent.py`)
- **Technology**: Claude 3.5 Sonnet (Anthropic)
- **Purpose**: Converts natural language to SQL queries
- **Key Features**:
  - Schema-aware query generation
  - Query validation and optimization
  - Error handling and fallback mechanisms

```python
class QueryAgent:
    def generate_query(self, user_input: str, context: Dict) -> Dict[str, Any]:
        # 1. Analyze user intent and context
        # 2. Map to database schema
        # 3. Generate optimized SQL query
        # 4. Validate query syntax and logic
        # 5. Return structured result with metadata
```

#### **Consent Management** (`src/langgraph/simple_consent.py`)
- **Technology**: Claude AI for sensitivity analysis
- **Purpose**: Handles data access permissions and compliance
- **Features**:
  - Automatic sensitivity analysis
  - User consent tracking
  - Alternative query suggestions

### **3. Data Processing Layer**

#### **Databricks Client** (`src/database/databricks_client.py`)
- **Technology**: Databricks SQL Connector
- **Purpose**: Handles all database operations
- **Key Features**:
  - Connection pooling and management
  - Query execution with error handling
  - Result caching for performance
  - Schema introspection

```python
class DatabricksClient:
    def execute_query(self, sql_query: str) -> Tuple[bool, Optional[pd.DataFrame], Optional[str]]:
        # 1. Validate connection and query
        # 2. Execute query against Databricks
        # 3. Process and validate results
        # 4. Handle errors gracefully
        # 5. Return structured result
```

#### **Data Transformation Pipeline**
- **Column Mapping**: Standardizes column names across different query results
- **Data Validation**: Ensures data quality and consistency
- **Result Processing**: Formats data for visualization and reporting

### **4. Visualization Engine**

#### **Campaign Charts** (`src/templates/campaign_charts.py`)
- **Technology**: Plotly + Pandas
- **Purpose**: Generates 12 different chart types
- **Chart Types**:
  1. Executive Summary Cards
  2. Performance Bar Charts
  3. Device Performance Pie Charts
  4. Revenue Trend Line Charts
  5. Geographic Heat Maps
  6. Creative Performance Tables
  7. Campaign Comparison Charts
  8. Time Series Analysis
  9. Correlation Matrices
  10. Funnel Analysis Charts
  11. Cohort Analysis
  12. Performance Dashboards

#### **Dynamic Templates** (`src/templates/dynamic_templates.py`)
- **Purpose**: Creates context-aware visualizations
- **Features**:
  - Auto-detection of best chart type
  - Responsive design for different screen sizes
  - Interactive tooltips and drill-down capabilities

### **5. Session Management Layer**

#### **Redis Client** (`src/session/redis_client.py`)
- **Technology**: Redis (In-memory data store)
- **Purpose**: Manages user sessions and chat history
- **Key Features**:
  - Session persistence across page refreshes
  - Chat history storage with TTL
  - User preference tracking
  - Performance optimization through caching

```python
class RedisClient:
    def set_session_data(self, session_id: str, key: str, value: Any, ttl: Optional[int] = None):
        # Store session data with optional TTL
        # Serialize complex objects to JSON
        # Handle Redis connection errors gracefully
```

#### **Chat State Manager** (`src/session/chat_state.py`)
- **Purpose**: Maintains conversation context and state
- **Features**:
  - Multi-turn conversation support
  - Context preservation across queries
  - State synchronization between components

---

## 🔄 **Data Flow Architecture**

### **Complete Request-Response Flow**

```
1. USER INPUT
   ↓
2. STREAMLIT UI CAPTURE
   ↓
3. SESSION MANAGEMENT (Redis)
   ↓
4. INTENT CLASSIFICATION (Claude AI)
   ↓
5. CONSENT CHECK (if data query)
   ↓
6. QUERY GENERATION (Claude AI + Schema)
   ↓
7. DATABRICKS EXECUTION
   ↓
8. RESULT PROCESSING & VALIDATION
   ↓
9. VISUALIZATION GENERATION (Plotly)
   ↓
10. RESPONSE FORMATTING
    ↓
11. UI RENDERING & DISPLAY
    ↓
12. CHAT HISTORY STORAGE (Redis + Databricks)
```

### **Detailed Flow Explanation**

#### **Phase 1: Input Processing**
1. **User Input Capture**: Streamlit captures natural language query
2. **Session Validation**: Redis validates and retrieves user session
3. **Context Building**: System builds conversation context from chat history

#### **Phase 2: AI Processing**
1. **Intent Classification**: Claude AI determines user intent (query, report, chart)
2. **Consent Analysis**: System checks if data access requires user consent
3. **Query Generation**: Claude AI converts natural language to SQL using schema context

#### **Phase 3: Data Processing**
1. **Query Execution**: Databricks executes SQL query against data warehouse
2. **Result Processing**: System processes and validates query results
3. **Data Transformation**: Results are transformed for visualization

#### **Phase 4: Output Generation**
1. **Visualization Creation**: Plotly generates appropriate charts
2. **Response Formatting**: System formats final response with data and visualizations
3. **UI Rendering**: Streamlit displays results to user

#### **Phase 5: State Management**
1. **Chat History Update**: Conversation is stored in Redis and Databricks
2. **Session State Update**: User session state is updated
3. **Context Preservation**: Context is maintained for follow-up queries

---

## 🛠️ **Technology Stack Deep Dive**

### **Frontend Technologies**

#### **Streamlit**
- **Purpose**: Web application framework
- **Why Chosen**: 
  - Rapid prototyping and development
  - Built-in data visualization capabilities
  - Python-native (matches backend)
  - Excellent for data science applications
- **Key Features Used**:
  - Real-time UI updates
  - Session state management
  - Built-in caching
  - Component library

#### **Plotly**
- **Purpose**: Interactive data visualization
- **Why Chosen**:
  - High-quality interactive charts
  - Multiple chart types support
  - Responsive design capabilities
  - Export functionality
- **Chart Types Implemented**: 12 different visualization types

### **AI/ML Technologies**

#### **LangGraph**
- **Purpose**: AI workflow orchestration
- **Why Chosen**:
  - Built for complex AI workflows
  - State management capabilities
  - Integration with LangChain
  - Scalable architecture
- **Key Features**:
  - Node-based workflow design
  - Conditional routing
  - State persistence
  - Error handling

#### **LangChain**
- **Purpose**: LLM application framework
- **Why Chosen**:
  - Comprehensive LLM integration
  - Prompt management
  - Memory and context handling
  - Tool integration
- **Components Used**:
  - ChatAnthropic (Claude integration)
  - Prompt templates
  - Memory management
  - Output parsing

#### **Claude 3.5 Sonnet (Anthropic)**
- **Purpose**: Large Language Model for natural language processing
- **Why Chosen**:
  - High accuracy for complex reasoning
  - Excellent SQL generation capabilities
  - Strong context understanding
  - Reliable API performance
- **Use Cases**:
  - Natural language to SQL conversion
  - Intent classification
  - Query optimization
  - Response generation

### **Data Technologies**

#### **Databricks**
- **Purpose**: Data warehouse and analytics platform
- **Why Chosen**:
  - Scalable data processing
  - SQL interface for complex queries
  - Integration with cloud platforms
  - High performance for analytics
- **Key Features**:
  - SQL Warehouse for query execution
  - Data catalog management
  - Schema enforcement
  - Performance optimization

#### **Pandas**
- **Purpose**: Data manipulation and analysis
- **Why Chosen**:
  - Powerful data processing capabilities
  - Integration with visualization libraries
  - SQL-like operations on DataFrames
  - Excellent performance for analytics
- **Key Operations**:
  - Data filtering and aggregation
  - Column mapping and transformation
  - Data validation and cleaning
  - Export to various formats

### **Infrastructure Technologies**

#### **Redis**
- **Purpose**: In-memory data store for session management
- **Why Chosen**:
  - High performance for caching
  - TTL support for session management
  - Simple key-value operations
  - Reliable persistence options
- **Use Cases**:
  - Session state storage
  - Chat history caching
  - Query result caching
  - User preference storage

#### **Python 3.8+**
- **Purpose**: Primary programming language
- **Why Chosen**:
  - Excellent data science ecosystem
  - Strong AI/ML library support
  - Rapid development capabilities
  - Large community and resources
- **Key Libraries**:
  - Streamlit for UI
  - Pandas for data processing
  - Plotly for visualization
  - LangChain for AI integration

---

## 🔒 **Security & Compliance Architecture**

### **Data Access Control**
- **Consent Management**: Multi-level consent system for data access
- **Sensitivity Analysis**: AI-powered analysis of query sensitivity
- **User Permissions**: Role-based access control
- **Audit Logging**: Complete audit trail of all data access

### **Data Privacy**
- **GDPR Compliance**: User consent tracking and data handling
- **Data Encryption**: Secure transmission and storage
- **Session Security**: Secure session management with TTL
- **API Security**: Secure API key management

---

## 📊 **Performance Architecture**

### **Caching Strategy**
- **Redis Caching**: Session data and frequently accessed results
- **Query Result Caching**: Cached query results for performance
- **Connection Pooling**: Databricks connection pooling
- **Lazy Loading**: On-demand data loading

### **Scalability Design**
- **Stateless Components**: Most components are stateless for horizontal scaling
- **Database Optimization**: Optimized queries and indexing
- **Async Processing**: Non-blocking operations where possible
- **Resource Management**: Efficient memory and CPU usage

---

## 🚀 **Deployment Architecture**

### **Development Environment**
- **Local Development**: Streamlit development server
- **Database**: Local Databricks connection
- **Cache**: Local Redis instance
- **Configuration**: Environment variables

### **Production Considerations**
- **Containerization**: Docker containers for deployment
- **Load Balancing**: Multiple application instances
- **Database Scaling**: Databricks auto-scaling
- **Monitoring**: Application and infrastructure monitoring

---

## 🔧 **Configuration Management**

### **Environment Variables**
```bash
# AI Configuration
ANTHROPIC_API_KEY=sk-ant-...
LANGSMITH_API_KEY=lsv2_pt_...

# Database Configuration
DATABRICKS_SERVER_HOSTNAME=dbc-xxx.cloud.databricks.com
DATABRICKS_HTTP_PATH=/sql/1.0/warehouses/xxx
DATABRICKS_ACCESS_TOKEN=dapi...

# Cache Configuration
REDIS_HOST=localhost
REDIS_PORT=6379
REDIS_PASSWORD=

# Application Configuration
STREAMLIT_SERVER_PORT=8501
STREAMLIT_SERVER_ADDRESS=localhost
```

### **Configuration Classes**
- **Centralized Config**: Single configuration management
- **Environment-specific**: Different configs for dev/prod
- **Secret Management**: Secure handling of API keys
- **Validation**: Configuration validation on startup

---

## 📈 **Monitoring & Observability**

### **Logging Strategy**
- **Structured Logging**: JSON-formatted logs for analysis
- **Log Levels**: DEBUG, INFO, WARNING, ERROR
- **Context Information**: Request IDs and user sessions
- **Performance Metrics**: Query execution times and success rates

### **Error Handling**
- **Graceful Degradation**: Fallback mechanisms for failures
- **User-friendly Messages**: Clear error messages for users
- **Error Recovery**: Automatic retry mechanisms
- **Alerting**: Critical error notifications

---

## 🎯 **Key Architectural Decisions**

### **1. Microservices-Inspired Design**
- **Decision**: Modular component architecture
- **Rationale**: Easier maintenance, testing, and scaling
- **Trade-offs**: Increased complexity vs. better separation of concerns

### **2. AI-First Approach**
- **Decision**: Heavy use of AI for query processing
- **Rationale**: Better user experience and natural language understanding
- **Trade-offs**: Higher computational costs vs. improved usability

### **3. Stateful Session Management**
- **Decision**: Redis-based session management
- **Rationale**: Better user experience with conversation context
- **Trade-offs**: Additional infrastructure vs. improved UX

### **4. Real-time Processing**
- **Decision**: Synchronous query processing
- **Rationale**: Immediate user feedback and results
- **Trade-offs**: Higher resource usage vs. better responsiveness

---

## 🔮 **Future Architecture Considerations**

### **Planned Enhancements**
1. **Microservices Migration**: Break down into independent services
2. **Event-Driven Architecture**: Implement event streaming
3. **Advanced Caching**: Multi-level caching strategy
4. **API Gateway**: Centralized API management
5. **Container Orchestration**: Kubernetes deployment

### **Scalability Improvements**
1. **Horizontal Scaling**: Multiple application instances
2. **Database Sharding**: Distribute data across multiple databases
3. **CDN Integration**: Global content delivery
4. **Load Balancing**: Intelligent request routing

This architecture provides a solid foundation for a scalable, maintainable, and user-friendly campaign analysis platform that can grow with business needs while maintaining high performance and reliability.
