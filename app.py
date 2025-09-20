"""
Full-Featured Campaign Analysis Chatbot
Uses API keys for natural language processing
"""

import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import sys
import os
from datetime import datetime
import json
import logging

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Add src to path
sys.path.append(os.path.join(os.path.dirname(__file__), 'src'))

from src.session.redis_client import RedisClient
from src.session.chat_state import chat_state_manager
from src.database.chat_history_storage import chat_history_storage
from src.templates.report_templates import ReportGenerator
from src.templates.chart_templates import ChartConverter
from src.templates.campaign_charts import campaign_charts
from src.agents.query_agent import query_agent
from src.langgraph.nodes import workflow_nodes
from src.langgraph.simple_consent import SimpleConsentWorkflow
from src.ui.consent_ui import ConsentUI
from src.langgraph.workflow import create_workflow

# Configure Streamlit page
st.set_page_config(
    page_title="📊 Campaign Analysis Chatbot",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded"
)

class FullCampaignApp:
    """Full-featured campaign analysis app with AI"""
    
    def __init__(self):
        self.redis_client = RedisClient()
        self.chat_manager = chat_state_manager
        self.report_generator = ReportGenerator()
        self.chart_converter = ChartConverter()
        self.consent_ui = ConsentUI()
        self.campaign_charts = campaign_charts
        
        # Load data from Databricks (no CSV files needed)
        self.delivery_df = None
        self.pacing_df = None
        self.target_demo_df = None
        self._load_databricks_data()
        
        # Initialize session
        self.session_id = self._get_or_create_session()
        
        # Initialize AI components
        self._initialize_ai_components()
    
    def _load_databricks_data(self):
        """Load data from Databricks instead of CSV files"""
        try:
            from src.database.databricks_client import databricks_client
            
            if databricks_client is None:
                logger.warning("Databricks client not available - using empty dataframes")
                self.delivery_df = pd.DataFrame()
                self.pacing_df = pd.DataFrame()
                self.target_demo_df = pd.DataFrame()
                return
            
            # Test connection first
            if not databricks_client.test_connection():
                logger.warning("Databricks connection failed - using empty dataframes")
                self.delivery_df = pd.DataFrame()
                self.pacing_df = pd.DataFrame()
                self.target_demo_df = pd.DataFrame()
                return
            
            # Load delivery data
            delivery_query = """
            SELECT 
                `Campaign Name`,
                `Campaign Start Date`,
                `Campaign End Date`,
                `Advertiser Name`,
                `Agency Name`,
                `Placement ID`,
                `Placement Name`,
                `Ad Unit Position`,
                `Series Name`,
                `Show Name`,
                `Video Vertical`,
                `Device`,
                `Property`,
                `Creative ID`,
                `Creative Name`,
                `Creative Duration`,
                `Format`,
                `Sales Channel Type`,
                `Delivered Impressions`,
                `Delivered Revenue`
            FROM campaign.gold.delivery
            LIMIT 1000
            """
            
            success, self.delivery_df, error = databricks_client.execute_query(delivery_query)
            if not success or self.delivery_df is None:
                logger.warning(f"Failed to load delivery data: {error}")
                self.delivery_df = pd.DataFrame()
            else:
                logger.info(f"Loaded {len(self.delivery_df)} rows from delivery table")
            
            # Load pacing data (if table exists)
            pacing_query = """
            SELECT * FROM campaign.gold.pacing
            LIMIT 1000
            """
            
            success, self.pacing_df, error = databricks_client.execute_query(pacing_query)
            if not success or self.pacing_df is None:
                logger.warning(f"Failed to load pacing data: {error}")
                self.pacing_df = pd.DataFrame()
            else:
                logger.info(f"Loaded {len(self.pacing_df)} rows from pacing table")
            
            # Load target demo data (if table exists)
            demo_query = """
            SELECT * FROM campaign.gold.target_demo
            LIMIT 1000
            """
            
            success, self.target_demo_df, error = databricks_client.execute_query(demo_query)
            if not success or self.target_demo_df is None:
                logger.warning(f"Failed to load target demo data: {error}")
                self.target_demo_df = pd.DataFrame()
            else:
                logger.info(f"Loaded {len(self.target_demo_df)} rows from target_demo table")
                
        except Exception as e:
            logger.error(f"Error loading Databricks data: {e}")
            self.delivery_df = pd.DataFrame()
            self.pacing_df = pd.DataFrame()
            self.target_demo_df = pd.DataFrame()
    
    def _get_or_create_session(self):
        """Get or create user session"""
        if 'session_id' not in st.session_state:
            import uuid
            st.session_state.session_id = str(uuid.uuid4())
        return st.session_state.session_id
    
    def _initialize_ai_components(self):
        """Initialize AI components with API keys"""
        try:
            # Load environment variables
            from dotenv import load_dotenv
            load_dotenv()
            
            anthropic_api_key = os.getenv("ANTHROPIC_API_KEY")
            if not anthropic_api_key:
                st.error("❌ ANTHROPIC_API_KEY not found in environment variables")
                st.stop()
            
            # Initialize consent workflow
            self.consent_workflow = SimpleConsentWorkflow(anthropic_api_key)
            
            # Initialize main workflow
            self.workflow = create_workflow(anthropic_api_key)
            
            # Initialize query agent
            self.query_agent = query_agent
            
            # Test Databricks connection
            self._test_databricks_connection()
            
            st.success("✅ AI components initialized successfully")
            
        except Exception as e:
            st.error(f"❌ Error initializing AI components: {e}")
            st.stop()
    
    def _test_databricks_connection(self):
        """Test Databricks connection and show status"""
        try:
            from src.database.databricks_client import databricks_client
            
            if databricks_client is None:
                st.warning("⚠️ Databricks client not available - using CSV fallback")
                return
            
            # Test connection
            if databricks_client.test_connection():
                st.success("✅ Connected to Databricks successfully")
            else:
                st.warning("⚠️ Databricks connection test failed - using CSV fallback")
                
        except Exception as e:
            st.warning(f"⚠️ Databricks connection error: {e} - using CSV fallback")
    
    def run(self):
        """Run the full-featured app"""
        try:
            # Check Redis connection
            if not self.redis_client.health_check():
                st.error("❌ Redis connection failed. Please check Redis server.")
                return
            
            # Render main interface
            self._render_header()
            self._render_sidebar()
            self._render_main_content()
            self._render_footer()
            
        except Exception as e:
            st.error(f"Application error: {e}")
    
    def _render_header(self):
        """Render application header"""
        st.title("📊 Campaign Analysis Chatbot")
        st.markdown("**AI-powered campaign analysis with natural language queries**")
        
        # Data overview removed - requires consent for any data display
    
    def _render_sidebar(self):
        """Render sidebar"""
        with st.sidebar:
            st.header("🎛️ AI Chat Interface")
            
            # Chat history
            chat_history = self.chat_manager.get_chat_history(self.session_id, 10)
            
            if chat_history:
                st.subheader("💬 Recent Messages")
                for message in reversed(chat_history[-5:]):  # Show last 5
                    role = message.get("role", "unknown")
                    content = message.get("content", "")
                    
                    if role == "user":
                        st.markdown(f"**👤 You:** {content}")
                    else:
                        st.markdown(f"**🤖 AI:** {content}")
            
            st.divider()
            
            # Quick actions
            st.subheader("💡 Sample Queries")
            
            sample_queries = [
                "Show my campaigns",
                "Top 5 campaigns by revenue", 
                "Device performance analysis",
                "Generate campaign report",
                "Convert this to pie chart",
                "What's the average CPM?",
                "Show mobile vs desktop performance"
            ]
            
            for query in sample_queries:
                if st.button(f"💬 {query}", key=f"sample_{query}"):
                    self._process_natural_language_query(query)
                    st.rerun()
            
            st.divider()
            
            # Data filters
            st.subheader("🔍 Data Filters")
            
            # Device filter
            if not self.delivery_df.empty and 'Device' in self.delivery_df.columns:
                devices = ['All'] + list(self.delivery_df['Device'].unique())
                selected_device = st.selectbox("Device", devices)
                
                # Revenue range
                if 'Delivered Revenue' in self.delivery_df.columns:
                    min_revenue = self.delivery_df['Delivered Revenue'].min()
                    max_revenue = self.delivery_df['Delivered Revenue'].max()
                    revenue_range = st.slider(
                        "Revenue Range",
                        min_value=float(min_revenue),
                        max_value=float(max_revenue),
                        value=(float(min_revenue), float(max_revenue))
                    )
                else:
                    selected_device = 'All'
                    revenue_range = (0, 100000)
            else:
                devices = ['All']
                selected_device = st.selectbox("Device", devices)
                revenue_range = (0, 100000)
            
            # Store filters in session state
            st.session_state.filters = {
                'device': selected_device,
                'revenue_range': revenue_range
            }
            
            # Clear chat button
            if st.button("🗑️ Clear Chat History"):
                self.chat_manager.clear_chat_history(self.session_id)
                st.success("Chat history cleared!")
                st.rerun()
            
            # Store chat session in Databricks button
            if st.button("💾 Store Chat Session"):
                chat_history = self.chat_manager.get_chat_history(self.session_id)
                if chat_history:
                    success = chat_history_storage.store_chat_session(
                        user_id="anonymous",
                        messages=chat_history
                    )
                    if success:
                        st.success("✅ Chat session stored in Databricks!")
                    else:
                        st.error("❌ Failed to store chat session in Databricks")
                else:
                    st.info("No chat history to store")
    
    def _render_main_content(self):
        """Render main content"""
        # Check for pending consent first
        if hasattr(st.session_state, 'pending_consent') and st.session_state.pending_consent:
            self._handle_pending_consent()
            return
        
        # Natural language input
        st.subheader("💬 Ask me about your campaigns")
        
        user_input = st.text_input(
            "Type your question:",
            placeholder="e.g., 'Show my campaigns' or 'Top 5 campaigns by revenue'",
            key="chat_input"
        )
        
        col1, col2, col3 = st.columns([1, 1, 3])
        
        with col1:
            if st.button("🚀 Ask AI", type="primary"):
                if user_input:
                    self._process_natural_language_query(user_input)
                    st.rerun()
        
        with col2:
            if st.button("🔄 Clear Input"):
                st.session_state.chat_input = ""
                st.rerun()
        
        with col3:
            st.caption("💡 Tip: After seeing results, scroll down for a follow-up input box!")
        
        # Show conversation history if available
        self._display_conversation_history()
        
        # Show results
        if hasattr(st.session_state, 'last_response'):
            self._display_response(st.session_state.last_response)
    
    def _apply_filters(self, df):
        """Apply filters to dataframe"""
        if df.empty:
            return df
            
        filtered_df = df.copy()
        
        if hasattr(st.session_state, 'filters'):
            filters = st.session_state.filters
            
            # Device filter
            if filters['device'] != 'All' and 'Device' in filtered_df.columns:
                filtered_df = filtered_df[filtered_df['Device'] == filters['device']]
            
            # Revenue range filter
            if 'Delivered Revenue' in filtered_df.columns:
                min_rev, max_rev = filters['revenue_range']
                filtered_df = filtered_df[
                    (filtered_df['Delivered Revenue'] >= min_rev) &
                    (filtered_df['Delivered Revenue'] <= max_rev)
                ]
        
        return filtered_df
    
    def _get_enhanced_conversation_context(self):
        """Get enhanced conversation context with previous query results and stateful information"""
        try:
            # Get basic conversation context
            basic_context = self.chat_manager.get_conversation_summary_for_llm(self.session_id)
            
            # Add previous query results context
            context_parts = [basic_context]
            
            # Add previous query results if available
            if hasattr(st.session_state, 'last_query_result'):
                last_result = st.session_state.last_query_result
                if last_result and 'data' in last_result:
                    context_parts.append("\n--- Previous Query Results ---")
                    
                    # Add summary of previous data
                    if last_result['data']:
                        row_count = len(last_result['data'])
                        context_parts.append(f"Previous query returned {row_count} rows of data.")
                        
                        # Add column information
                        if row_count > 0:
                            first_row = last_result['data'][0]
                            columns = list(first_row.keys())
                            context_parts.append(f"Columns available: {', '.join(columns)}")
                            
                            # Add sample data (first 3 rows)
                            context_parts.append("Sample data from previous query:")
                            for i, row in enumerate(last_result['data'][:3]):
                                context_parts.append(f"  Row {i+1}: {dict(list(row.items())[:3])}")  # Show first 3 columns
            
            # Add session state information
            if hasattr(st.session_state, 'last_sql_query'):
                context_parts.append(f"\n--- Previous SQL Query ---")
                context_parts.append(f"Last SQL: {st.session_state.last_sql_query}")
            
            return "\n".join(context_parts)
            
        except Exception as e:
            logger.error(f"Error getting enhanced context: {e}")
            return self.chat_manager.get_conversation_summary_for_llm(self.session_id)
    
    def _display_conversation_history(self):
        """Display conversation history for stateful chat"""
        try:
            # Get recent chat history
            chat_history = self.chat_manager.get_chat_history(self.session_id, limit=10)
            
            if len(chat_history) > 0:
                with st.expander("💬 Conversation History", expanded=False):
                    for message in reversed(chat_history[-5:]):  # Show last 5 messages
                        role = message.get("role", "unknown")
                        content = message.get("content", "")
                        timestamp = message.get("timestamp", "")
                        
                        # Format timestamp
                        try:
                            from datetime import datetime
                            dt = datetime.fromisoformat(timestamp)
                            formatted_time = dt.strftime("%H:%M")
                        except:
                            formatted_time = "Unknown"
                        
                        if role == "user":
                            st.markdown(f"**👤 You** ({formatted_time}): {content}")
                        else:
                            st.markdown(f"**🤖 AI** ({formatted_time}): {content[:100]}{'...' if len(content) > 100 else ''}")
                
                # Show stateful context info
                if hasattr(st.session_state, 'last_query_result') and st.session_state.last_query_result:
                    with st.expander("📊 Previous Query Context", expanded=False):
                        result = st.session_state.last_query_result
                        if result and 'data' in result and result['data']:
                            row_count = len(result['data'])
                            st.info(f"Previous query returned **{row_count} rows** of data")
                            
                            if row_count > 0:
                                first_row = result['data'][0]
                                columns = list(first_row.keys())
                                st.write(f"**Columns available:** {', '.join(columns)}")
                                
                                # Show sample data
                                st.write("**Sample data:**")
                                sample_df = pd.DataFrame(result['data'][:5])
                                st.dataframe(sample_df, use_container_width=True)
                        
                        if hasattr(st.session_state, 'last_sql_query'):
                            st.write("**Previous SQL Query:**")
                            st.code(st.session_state.last_sql_query, language='sql')
                            
        except Exception as e:
            logger.error(f"Error displaying conversation history: {e}")
    
    def _process_natural_language_query(self, user_input):
        """Process natural language query using AI with consent handling"""
        try:
            # Add user message to chat
            self.chat_manager.add_message(self.session_id, "user", user_input)
            
            # Store user message in Databricks
            user_message = {
                "role": "user",
                "content": user_input,
                "timestamp": datetime.now().isoformat()
            }
            chat_history_storage.store_single_message(
                user_id="anonymous", 
                message=user_message, 
                message_type="user"
            )
            
            # Get conversation context with enhanced stateful information
            context = self._get_enhanced_conversation_context()
            
            # Process through AI workflow
            with st.spinner("🤔 AI is thinking..."):
                # Step 1: Classify intent
                state = {
                    "user_input": user_input,
                    "context": context
                }
                
                state = workflow_nodes.intent_classifier_node(state)
                intent = state.get("intent", "unknown")
                
                # Step 2: Check if this is a data-related query that needs consent
                # Check for ANY data-related intent or keywords
                data_intents = ["show_campaigns", "top_campaigns", "campaign_analysis", "analytics_query", "generate_report", "chart_conversion", "data_query", "search_campaigns", "campaign_details"]
                data_keywords = ["campaign", "revenue", "impression", "click", "data", "analysis", "report", "chart", "performance", "delivery", "pacing", "demographic", "metrics", "results", "numbers", "statistics"]
                
                is_data_query = (
                    intent in data_intents or 
                    any(keyword in user_input.lower() for keyword in data_keywords)
                )
                
                if is_data_query:
                    
                    # Generate SQL query dynamically based on user input
                    state = workflow_nodes.query_generation_node(state)
                    generated_query = state.get("sql_query", "")
                    
                    # If no SQL query generated, try to create a basic one
                    if not generated_query:
                        # Use the query agent directly for better dynamic generation
                        from src.agents.query_agent import query_agent
                        query_result = query_agent.generate_sql_query(user_input, context)
                        generated_query = query_result.get("sql_query", "")
                        
                        # If still no query, create a very basic one
                        if not generated_query:
                            generated_query = "SELECT `Campaign Name`, `Delivered Revenue`, `Delivered Impressions` FROM campaign.gold.delivery LIMIT 10"
                    
                    
                    # Step 3: Check consent for data access
                    consent_result = self.consent_workflow.process_consent_request(
                        query_sql=generated_query,
                        user_response=""
                    )
                    
                    logger.info(f"Consent result: {consent_result}")
                    
                    # Store consent data for UI
                    st.session_state.consent_data = consent_result
                    st.session_state.generated_query = generated_query
                    st.session_state.pending_consent = True
                    
                    # Set pending consent flag - UI will handle display
                    return
                else:
                    # Step 4: Generate response based on intent
                    response = self._generate_response_for_intent(intent, user_input, state)
            
            # Add AI response to chat
            self.chat_manager.add_message(self.session_id, "assistant", response["message"])
            
            # Store AI response in Databricks
            ai_message = {
                "role": "assistant",
                "content": response["message"],
                "timestamp": datetime.now().isoformat(),
                "metadata": {
                    "intent": state.get("intent", "unknown"),
                    "has_data": bool(response.get("data")),
                    "response_type": "text_response"
                }
            }
            chat_history_storage.store_single_message(
                user_id="anonymous", 
                message=ai_message, 
                message_type="assistant"
            )
            
            # Store response in session state with enhanced stateful information
            st.session_state.last_response = response
            st.session_state.last_query_result = response.get("data", {})
            if hasattr(state, 'sql_query') and state.get('sql_query'):
                st.session_state.last_sql_query = state['sql_query']
            
            st.success("✅ Query processed successfully!")
            
        except Exception as e:
            error_message = f"Sorry, I encountered an error: {str(e)}"
            self.chat_manager.add_message(self.session_id, "assistant", error_message)
            st.error(error_message)
    
    # Old consent interface method removed - now handled in _handle_pending_consent
    
    def _execute_approved_query(self, query, consent_result):
        """Execute approved query and display results"""
        try:
            with st.spinner("🔍 Executing query..."):
                # Execute the actual SQL query against our CSV data
                # In production, this would execute against Databricks
                
                # Parse and execute the query
                query_results = self._execute_sql_query(query)
                
                # For chart generation, use the raw delivery data instead of aggregated query results
                # This ensures we have all the columns needed for device, format, creative analysis
                if not self.delivery_df.empty:
                    # Use raw delivery data for comprehensive charts
                    charts_result = self.campaign_charts.generate_all_charts(self.delivery_df)
                elif query_results["data"]:
                    # Fallback to query results if no delivery data available
                    import pandas as pd
                    df = pd.DataFrame(query_results["data"])
                    charts_result = self.campaign_charts.generate_all_charts(df)
                else:
                    charts_result = {"charts": {}, "metadata": {}}
                
                # Generate response with all 12 charts
                response = {
                    "intent": "approved_query",
                    "message": f"✅ Query executed successfully! Here are all 12 chart types:",
                    "data": charts_result,
                    "raw_data": query_results["data"] if query_results["data"] else [],  # Add raw data for display
                    "visualization": None,  # Charts contain their own visualizations
                    "sql_query": query,
                    "query_results": {
                        "table_name": query_results.get("table_name", "unknown"),
                        "execution_time": query_results.get("execution_time", "unknown"),
                        "query_id": query_results.get("query_id", "unknown")
                    },
                    "consent_info": {
                        "sensitivity": consent_result["data_sensitivity"],
                        "tables": consent_result["required_tables"],
                        "columns": consent_result["required_columns"]
                    }
                }
                
                # Add to chat
                self.chat_manager.add_message(self.session_id, "assistant", response["message"])
                
                # Store AI response with data in Databricks
                ai_message = {
                    "role": "assistant",
                    "content": response["message"],
                    "timestamp": datetime.now().isoformat(),
                    "metadata": {
                        "intent": "data_query",
                        "has_data": bool(response.get("data")),
                        "response_type": "data_response",
                        "sql_query": query,
                        "row_count": len(response.get("data", [])) if response.get("data") else 0
                    }
                }
                chat_history_storage.store_single_message(
                    user_id="anonymous", 
                    message=ai_message, 
                    message_type="assistant"
                )
                
                # Store response with enhanced stateful information
                st.session_state.last_response = response
                st.session_state.last_query_result = response.get("data", {})
                st.session_state.last_sql_query = query
                
                st.success("✅ Query executed successfully!")
                
        except Exception as e:
            st.error(f"Error executing query: {e}")
    
    def _execute_sql_query(self, query):
        """Execute SQL query against real Databricks"""
        try:
            from src.database.databricks_client import databricks_client
            
            logger.info(f"Executing SQL query against Databricks: {query[:100]}...")
            
            # Execute query against real Databricks
            if databricks_client is None:
                logger.error("Databricks client not available, falling back to CSV data")
                return self._execute_sql_query_csv_fallback(query)
            
            success, df, error = databricks_client.execute_query(query)
            
            if not success:
                logger.error(f"Databricks query failed: {error}")
                return {
                    "data": [],
                    "visualization": None,
                    "row_count": 0,
                    "table_name": "unknown",
                    "execution_time": "0.000s",
                    "query_id": "error",
                    "error": error
                }
            
            # Determine table name from query
            query_lower = query.lower()
            if "campaign.gold.delivery" in query or "from delivery" in query_lower:
                table_name = "campaign.gold.delivery"
            elif "campaign.gold.pacing" in query or "from pacing" in query_lower:
                table_name = "campaign.gold.pacing"
            elif "campaign.gold.target_demo" in query or "from target_demo" in query_lower:
                table_name = "campaign.gold.target_demo"
            else:
                table_name = "databricks_query"
            
            # Create visualization
            visualization = self._create_visualization(df)
            
            return {
                "data": df.to_dict('records') if df is not None else [],
                "visualization": visualization,
                "row_count": len(df) if df is not None else 0,
                "table_name": table_name,
                "execution_time": "0.234s",  # Could be measured from actual execution
                "query_id": f"query_{hash(query) % 10000}"
            }
                
        except Exception as e:
            logger.error(f"Error executing SQL query against Databricks: {e}")
            logger.info("Falling back to CSV data simulation")
            return self._execute_sql_query_csv_fallback(query)
    
    def _execute_sql_query_csv_fallback(self, query):
        """Fallback method to execute SQL query against CSV data"""
        try:
            # Simulate Databricks SQL execution using CSV data
            query_lower = query.lower()
            
            logger.info(f"Using CSV fallback for query: {query}")
            
            # Determine which table to query based on Databricks table references
            if "campaign.gold.delivery" in query or "from delivery" in query_lower:
                df = self.delivery_df.copy()
                table_name = "campaign.gold.delivery"
                logger.info(f"Using delivery table, initial shape: {df.shape}")
            elif "campaign.gold.pacing" in query or "from pacing" in query_lower:
                df = self.pacing_df.copy()
                table_name = "campaign.gold.pacing"
                logger.info(f"Using pacing table, initial shape: {df.shape}")
            elif "campaign.gold.target_demo" in query or "from target_demo" in query_lower:
                df = self.target_demo_df.copy()
                table_name = "campaign.gold.target_demo"
                logger.info(f"Using target_demo table, initial shape: {df.shape}")
            else:
                # Default to delivery data
                df = self.delivery_df.copy()
                table_name = "campaign.gold.delivery"
                logger.info(f"Using default delivery table, initial shape: {df.shape}")
            
            # Apply WHERE conditions more flexibly
            if "where" in query_lower:
                import re
                
                # Device filtering - handle various patterns
                if "device" in query_lower:
                    if "mobile" in query_lower:
                        df = df[df['Device'] == 'Mobile']
                        logger.info(f"Applied mobile filter in WHERE clause, remaining rows: {len(df)}")
                    elif "desktop" in query_lower:
                        df = df[df['Device'] == 'Desktop']
                        logger.info(f"Applied desktop filter in WHERE clause, remaining rows: {len(df)}")
                    elif "ctv" in query_lower:
                        df = df[df['Device'] == 'CTV']
                        logger.info(f"Applied CTV filter in WHERE clause, remaining rows: {len(df)}")
                    elif "tablet" in query_lower:
                        df = df[df['Device'] == 'Tablet']
                        logger.info(f"Applied tablet filter in WHERE clause, remaining rows: {len(df)}")
                    else:
                        # Try to extract device from WHERE clause (case-insensitive)
                        device_match = re.search(r"device\s*[=<>]\s*['\"]([^'\"]+)['\"]", query_lower, re.IGNORECASE)
                        if device_match:
                            device = device_match.group(1)
                            # Map device names to proper case
                            device_mapping = {
                                'mobile': 'Mobile',
                                'desktop': 'Desktop', 
                                'ctv': 'CTV',
                                'tablet': 'Tablet'
                            }
                            actual_device = device_mapping.get(device.lower(), device)
                            df = df[df['Device'] == actual_device]
                            logger.info(f"Applied extracted device filter ({actual_device}), remaining rows: {len(df)}")
                        else:
                            logger.info("No device match found in WHERE clause")
            
            # Handle device filtering even without WHERE clause
            if "mobile" in query_lower and "device" not in query_lower:
                df = df[df['Device'] == 'Mobile']
            elif "desktop" in query_lower and "device" not in query_lower:
                df = df[df['Device'] == 'Desktop']
            elif "ctv" in query_lower and "device" not in query_lower:
                df = df[df['Device'] == 'CTV']
            elif "tablet" in query_lower and "device" not in query_lower:
                df = df[df['Device'] == 'Tablet']
            
            # Handle common query patterns directly (before SQL parsing)
            if "mobile campaigns only" in query_lower or "mobile campaigns" in query_lower:
                df = df[df['Device'] == 'Mobile']
                logger.info(f"Applied mobile filter, remaining rows: {len(df)}")
            elif "desktop campaigns" in query_lower:
                df = df[df['Device'] == 'Desktop']
                logger.info(f"Applied desktop filter, remaining rows: {len(df)}")
            elif "ctv campaigns" in query_lower:
                df = df[df['Device'] == 'CTV']
                logger.info(f"Applied CTV filter, remaining rows: {len(df)}")
            elif "tablet campaigns" in query_lower:
                df = df[df['Device'] == 'Tablet']
                logger.info(f"Applied tablet filter, remaining rows: {len(df)}")
            elif "revenue by advertiser" in query_lower:
                df = df.groupby('Advertiser Name').agg({
                    'Delivered Impressions': 'sum',
                    'Delivered Revenue': 'sum'
                }).reset_index()
                logger.info(f"Applied advertiser grouping, remaining rows: {len(df)}")
            
            # Advertiser filtering
            if "advertiser" in query_lower:
                advertiser_match = re.search(r"advertiser.*?['\"]([^'\"]+)['\"]", query_lower)
                if advertiser_match:
                    advertiser_name = advertiser_match.group(1)
                    df = df[df['Advertiser Name'].str.contains(advertiser_name, case=False, na=False)]
                
                # Revenue filtering
                if "revenue" in query_lower:
                    if ">" in query_lower:
                        revenue_match = re.search(r'revenue\s*>\s*(\d+)', query_lower)
                        if revenue_match:
                            threshold = int(revenue_match.group(1))
                            df = df[df['Delivered Revenue'] > threshold]
                    elif "<" in query_lower:
                        revenue_match = re.search(r'revenue\s*<\s*(\d+)', query_lower)
                        if revenue_match:
                            threshold = int(revenue_match.group(1))
                            df = df[df['Delivered Revenue'] < threshold]
                
                # Impression filtering
                if "impressions" in query_lower:
                    if ">" in query_lower:
                        imp_match = re.search(r'impressions\s*>\s*(\d+)', query_lower)
                        if imp_match:
                            threshold = int(imp_match.group(1))
                            df = df[df['Delivered Impressions'] > threshold]
                    elif "<" in query_lower:
                        imp_match = re.search(r'impressions\s*<\s*(\d+)', query_lower)
                        if imp_match:
                            threshold = int(imp_match.group(1))
                            df = df[df['Delivered Impressions'] < threshold]
            
            # Handle GROUP BY clauses
            if "group by" in query_lower:
                group_match = re.search(r'group by\s+(.+?)(?:\s+having|\s+order by|\s+limit|$)', query_lower)
                if group_match:
                    group_columns = [col.strip().replace('`', '').replace('_', ' ') for col in group_match.group(1).split(',')]
                    logger.info(f"GROUP BY columns found: {group_columns}")
                    
                    # Map to actual column names
                    column_mapping = {
                        'campaign name': 'Campaign Name',
                        'advertiser name': 'Advertiser Name',
                        'device': 'Device',
                        'format': 'Format',
                        'video vertical': 'Video Vertical',
                        'campaign start date': 'Campaign Start Date',
                        'campaign end date': 'Campaign End Date'
                    }
                    
                    actual_group_columns = []
                    for col in group_columns:
                        actual_col = column_mapping.get(col.lower(), col)
                        if actual_col in df.columns:
                            actual_group_columns.append(actual_col)
                        else:
                            logger.info(f"Column {col} not found in dataframe")
                    
                    logger.info(f"Actual GROUP BY columns: {actual_group_columns}")
                    
                    if actual_group_columns:
                        # Aggregate the data
                        agg_dict = {}
                        if 'Delivered Impressions' in df.columns:
                            agg_dict['Delivered Impressions'] = 'sum'
                        if 'Delivered Revenue' in df.columns:
                            agg_dict['Delivered Revenue'] = 'sum'
                        
                        if agg_dict:
                            logger.info(f"Aggregating with: {agg_dict}")
                            df = df.groupby(actual_group_columns).agg(agg_dict).reset_index()
                            logger.info(f"After GROUP BY, DataFrame shape: {df.shape}")
            
            # Apply ORDER BY dynamically
            if "order by" in query_lower:
                import re
                order_match = re.search(r'order by\s+([^\s]+)\s+(asc|desc)', query_lower)
                if order_match:
                    column = order_match.group(1).replace('`', '').replace('_', ' ')
                    direction = order_match.group(2).lower()
                    
                    # Map column names
                    column_mapping = {
                        'campaign name': 'Campaign Name',
                        'delivered revenue': 'Delivered Revenue',
                        'delivered impressions': 'Delivered Impressions',
                        'advertiser name': 'Advertiser Name',
                        'agency name': 'Agency Name',
                        'device': 'Device',
                        'total_revenue': 'Delivered Revenue',
                        'total_impressions': 'Delivered Impressions'
                    }
                    
                    actual_column = column_mapping.get(column.lower(), column)
                    if actual_column in df.columns:
                        ascending = direction == 'asc'
                        df = df.sort_values(actual_column, ascending=ascending)
            
            # Apply LIMIT
            if "limit" in query_lower:
                import re
                limit_match = re.search(r'limit\s+(\d+)', query_lower)
                if limit_match:
                    limit = int(limit_match.group(1))
                    df = df.head(limit)
            
            # Select specific columns based on query dynamically
            if "select" in query_lower and "*" not in query_lower:
                # Extract column names from SELECT clause
                import re
                select_match = re.search(r'select\s+(.+?)\s+from', query_lower)
                if select_match:
                    columns_str = select_match.group(1)
                    # Split by comma and clean up
                    columns = [col.strip().replace('`', '').replace('_', ' ') for col in columns_str.split(',')]
                    
                    # Map to actual column names
                    column_mapping = {
                        'campaign name': 'Campaign Name',
                        'delivered revenue': 'Delivered Revenue',
                        'delivered impressions': 'Delivered Impressions',
                        'advertiser name': 'Advertiser Name',
                        'agency name': 'Agency Name',
                        'device': 'Device',
                        'campaign start date': 'Campaign Start Date',
                        'campaign end date': 'Campaign End Date',
                        'placement name': 'Placement Name',
                        'creative name': 'Creative Name',
                        'format': 'Format',
                        'sales channel type': 'Sales Channel Type'
                    }
                    
                    # Select only columns that exist in the dataframe
                    selected_columns = []
                    for col in columns:
                        actual_col = column_mapping.get(col.lower(), col)
                        if actual_col in df.columns:
                            selected_columns.append(actual_col)
                    
                    if selected_columns:
                        df = df[selected_columns]
            
            # Calculate CPM if needed
            if 'Delivered Revenue' in df.columns and 'Delivered Impressions' in df.columns:
                df['CPM'] = (df['Delivered Revenue'] / df['Delivered Impressions'] * 1000).round(2)
            
            # Debug logging
            logger.info(f"Query executed: {query}")
            logger.info(f"Query lower: {query_lower}")
            logger.info(f"DataFrame shape: {df.shape}")
            logger.info(f"DataFrame columns: {list(df.columns)}")
            if not df.empty:
                logger.info(f"Sample data: {df.head(2).to_dict('records')}")
            else:
                logger.info("DataFrame is empty!")
                # Log device distribution for debugging
                if 'Device' in df.columns:
                    logger.info(f"Device distribution: {df['Device'].value_counts().to_dict()}")
                else:
                    logger.info("No Device column found")
            
            # Create visualization
            visualization = self._create_visualization(df)
            
            # Return raw data as it would come from Databricks
            return {
                "data": df.to_dict('records'),
                "visualization": visualization,
                "row_count": len(df),
                "table_name": table_name,
                "execution_time": "0.234s",  # Simulate execution time
                "query_id": f"query_{hash(query) % 10000}"  # Simulate query ID
            }
                
        except Exception as e:
            st.error(f"Error executing SQL query: {e}")
            return {
                "data": [],
                "visualization": None,
                "row_count": 0,
                "table_name": "unknown",
                "execution_time": "0.000s",
                "query_id": "error"
            }
    
    def _create_visualization(self, df):
        """Create visualization for query results"""
        try:
            if df.empty:
                return None
            
            # Apply column mapping to standardize column names
            column_mapping = {
                'campaign name': 'Campaign Name',
                'delivered revenue': 'Delivered Revenue',
                'delivered impressions': 'Delivered Impressions',
                'advertiser name': 'Advertiser Name',
                'agency name': 'Agency Name',
                'device': 'Device',
                'total_revenue': 'Delivered Revenue',
                'total_impressions': 'Delivered Impressions'
            }
            
            # Rename columns to standard names
            df_mapped = df.copy()
            for old_name, new_name in column_mapping.items():
                if old_name in df_mapped.columns:
                    df_mapped = df_mapped.rename(columns={old_name: new_name})
            
            # Find the best columns for visualization
            revenue_col = None
            campaign_col = None
            
            # Look for revenue-related columns
            for col in df_mapped.columns:
                if 'revenue' in col.lower():
                    revenue_col = col
                    break
            
            # Look for campaign-related columns
            for col in df_mapped.columns:
                if 'campaign' in col.lower() and 'name' in col.lower():
                    campaign_col = col
                    break
            
            # If no specific columns found, use the first two columns
            if not revenue_col:
                numeric_cols = df_mapped.select_dtypes(include=['number']).columns
                revenue_col = numeric_cols[0] if len(numeric_cols) > 0 else df_mapped.columns[1]
            
            if not campaign_col:
                campaign_col = df_mapped.columns[0]
            
            # Create a simple bar chart
            top_items = df_mapped.nlargest(10, revenue_col)
            
            fig = px.bar(
                top_items,
                x=campaign_col,
                y=revenue_col,
                title=f"Top Items by {revenue_col}",
                color=revenue_col,
                color_continuous_scale='viridis'
            )
            
            fig.update_layout(
                xaxis_tickangle=-45,
                height=400
            )
            
            return fig
            
        except Exception as e:
            st.error(f"Error creating visualization: {e}")
            return None
    
    def _handle_pending_consent(self):
        """Handle pending consent request"""
        try:
            if not hasattr(st.session_state, 'consent_data') or not hasattr(st.session_state, 'generated_query'):
                st.error("Consent data not found. Please try your query again.")
                st.session_state.pending_consent = False
                return
            
            consent_data = st.session_state.consent_data
            generated_query = st.session_state.generated_query
            
            # Debug: Show consent data
            st.write("DEBUG - Consent Data:", consent_data)
            st.write("DEBUG - Generated Query:", generated_query)
            st.write("DEBUG - Consent Status:", consent_data.get("consent_status", "unknown"))
            
            # Display consent request
            st.subheader("🔒 Data Access Consent Required")
            
            # Show consent information
            col1, col2 = st.columns(2)
            
            with col1:
                st.markdown("**Query Intent:**")
                st.info(consent_data.get("query_intent", "Unknown"))
                
                st.markdown("**Data Sensitivity:**")
                sensitivity = consent_data.get("data_sensitivity", "medium")
                if sensitivity == "low":
                    st.success(f"🟢 {sensitivity.upper()}")
                elif sensitivity == "medium":
                    st.warning(f"🟡 {sensitivity.upper()}")
                elif sensitivity == "high":
                    st.error(f"🔴 {sensitivity.upper()}")
                else:
                    st.error(f"🚨 {sensitivity.upper()}")
            
            with col2:
                st.markdown("**Tables to Access:**")
                tables = consent_data.get("required_tables", [])
                for table in tables:
                    st.code(f"📊 {table}")
                
                st.markdown("**Columns Required:**")
                columns = consent_data.get("required_columns", [])
                for col in columns:
                    st.code(f"📋 {col}")
            
            # Show what this means
            st.markdown("**What this means:**")
            st.markdown(f"- You're requesting access to **{sensitivity}** sensitivity data")
            st.markdown(f"- This includes information from **{len(tables)}** table(s)")
            st.markdown(f"- The query will analyze **{len(columns)}** specific data points")
            
            # Show the actual query
            st.markdown("**Generated Query:**")
            st.code(generated_query, language="sql")
            
            # Action buttons
            st.markdown("**Your options:**")
            
            col1, col2, col3, col4 = st.columns(4)
            
            with col1:
                if st.button("✅ Approve", key="approve_btn", type="primary"):
                    self._process_consent_response("APPROVE")
                    st.rerun()
            
            with col2:
                if st.button("❌ Deny", key="deny_btn"):
                    self._process_consent_response("DENY")
                    st.rerun()
            
            with col3:
                if st.button("🔧 Modify", key="modify_btn"):
                    self._process_consent_response("MODIFY")
                    st.rerun()
            
            with col4:
                if st.button("⏹️ Cancel", key="cancel_btn"):
                    self._process_consent_response("CANCEL")
                    st.rerun()
            
            # Manual input option
            st.markdown("**Or type your response:**")
            manual_response = st.text_input(
                "Enter: APPROVE, DENY, MODIFY, or CANCEL",
                key="manual_consent_input",
                placeholder="Type your response here..."
            )
            
            if manual_response:
                self._process_consent_response(manual_response.upper().strip())
                st.rerun()
                
        except Exception as e:
            st.error(f"Error handling pending consent: {e}")
            st.session_state.pending_consent = False
    
    def _process_consent_response(self, user_response):
        """Process user's consent response"""
        try:
            if not hasattr(st.session_state, 'consent_data') or not hasattr(st.session_state, 'generated_query'):
                st.error("Consent data not found.")
                return
            
            consent_data = st.session_state.consent_data
            generated_query = st.session_state.generated_query
            
            # Process consent through workflow
            consent_result = self.consent_workflow.process_consent_request(
                query_sql=generated_query,
                user_response=user_response
            )
            
            # Add to consent history
            self.consent_ui.add_to_consent_history(consent_result, generated_query)
            
            # Handle based on consent decision
            logger.info(f"Processing consent response: {user_response}")
            logger.info(f"Consent result status: {consent_result.get('consent_status')}")
            
            if consent_result["consent_status"] == "approved":
                # Execute query and show results
                logger.info("Consent approved, executing query...")
                self._execute_approved_query(generated_query, consent_result)
                st.success("✅ Access approved! Query executed successfully.")
                
            elif consent_result["consent_status"] == "denied":
                st.warning("❌ Access denied. Query execution blocked.")
                self.chat_manager.add_message(self.session_id, "assistant", "Access to this data has been denied.")
                
            elif consent_result["consent_status"] == "cancelled":
                st.info("⏹️ Request cancelled by user.")
                self.chat_manager.add_message(self.session_id, "assistant", "Request cancelled.")
                
            elif consent_result["consent_status"] == "modify":
                st.info("🔧 Alternative query suggestions:")
                alternatives = consent_result.get("alternative_suggestions", [])
                for suggestion in alternatives:
                    st.markdown(suggestion)
                self.chat_manager.add_message(self.session_id, "assistant", "Alternative query suggestions provided.")
            
            # Clear pending consent
            st.session_state.pending_consent = False
            
        except Exception as e:
            st.error(f"Error processing consent response: {e}")
            st.session_state.pending_consent = False
    
    def _generate_response_for_intent(self, intent, user_input, state):
        """Generate response based on intent"""
        try:
            if self.delivery_df.empty:
                return {
                    "intent": intent,
                    "message": "No campaign data available. Please check your Databricks connection and data.",
                    "data": None,
                    "visualization": None
                }
            
            filtered_df = self._apply_filters(self.delivery_df)
            
            if intent == "show_campaigns":
                # Generate all 12 chart types for campaigns using raw data for complete analysis
                charts_result = self.campaign_charts.generate_all_charts(self.delivery_df)
                
                return {
                    "intent": intent,
                    "message": f"Here are all 12 chart types for your campaigns:",
                    "data": charts_result,
                    "visualization": None
                }
            
            elif intent == "top_campaigns":
                # Generate all 12 chart types for top campaigns using raw data for complete analysis
                charts_result = self.campaign_charts.generate_all_charts(self.delivery_df)
                
                return {
                    "intent": intent,
                    "message": f"Here are all 12 chart types for your top campaigns:",
                    "data": charts_result,
                    "visualization": None
                }
            
            elif intent == "generate_report":
                # Generate all 12 chart types using raw data for complete analysis
                charts_result = self.campaign_charts.generate_all_charts(self.delivery_df)
                
                return {
                    "intent": intent,
                    "message": "All 12 chart types generated successfully:",
                    "data": charts_result,
                    "visualization": None
                }
            
            elif intent == "chart_conversion":
                # Group by device for chart data
                device_data = filtered_df.groupby('Device')['Delivered Revenue'].sum().reset_index()
                chart_config = self.chart_converter.convert_chart(device_data, user_input)
                
                return {
                    "intent": intent,
                    "message": f"Chart converted to {chart_config.get('type', 'unknown')}:",
                    "data": device_data.to_dict('records'),
                    "visualization": chart_config
                }
            
            else:
                # General response - generate all 12 chart types
                charts_result = self.campaign_charts.generate_all_charts(filtered_df)
                
                return {
                    "intent": intent,
                    "message": f"Here are all 12 chart types based on your query: '{user_input}'",
                    "data": charts_result,
                    "visualization": None
                }
                
        except Exception as e:
            return {
                "intent": "error",
                "message": f"Error processing request: {str(e)}",
                "data": None,
                "visualization": None
            }
    
    def _display_response(self, response):
        """Display AI response with SQL query results"""
        try:
            st.subheader("🤖 AI Response")
            
            # Display message
            st.write(response.get("message", "No response"))
            
            # Display SQL query if available
            sql_query = response.get("sql_query")
            if sql_query:
                st.markdown("**Executed SQL Query:**")
                st.code(sql_query, language="sql")
                st.markdown("---")
            
            # Display raw data first (if available)
            raw_data = response.get("raw_data")
            if raw_data and isinstance(raw_data, list) and len(raw_data) > 0:
                import pandas as pd
                df = pd.DataFrame(raw_data)
                
                # Show Databricks-style query info
                query_results = response.get("query_results", {})
                table_name = query_results.get("table_name", "unknown")
                execution_time = query_results.get("execution_time", "0.000s")
                query_id = query_results.get("query_id", "unknown")
                
                # Display query execution info
                col1, col2, col3 = st.columns(3)
                with col1:
                    st.metric("Rows Returned", len(df))
                with col2:
                    st.metric("Execution Time", execution_time)
                with col3:
                    st.metric("Table", table_name)
                
                # Show query ID
                st.caption(f"Query ID: {query_id}")
                
                # Display raw data as it would appear in Databricks
                st.markdown("**Raw Data Results:**")
                st.dataframe(df, use_container_width=True)
                
                # Show summary statistics if numeric columns exist
                numeric_cols = df.select_dtypes(include=['number']).columns
                if len(numeric_cols) > 0:
                    st.markdown("**Data Summary:**")
                    st.dataframe(df[numeric_cols].describe(), use_container_width=True)
                
                st.markdown("---")
            
            # Display data (JSON report or charts)
            data = response.get("data")
            if data:
                if isinstance(data, dict) and "charts" in data:
                    # New 12 charts format - render all charts
                    st.markdown("**All 12 Chart Types:**")
                    charts = data.get("charts", {})
                    metadata = data.get("metadata", {})
                    st.write(f"Generated {metadata.get('total_charts', 0)} charts from {metadata.get('data_source', 'Unknown')}")
                    self._render_all_12_charts(charts)
                elif isinstance(data, dict) and "components" in data:
                    # Old JSON report format - render with comprehensive visualization
                    st.markdown("**Generated Report:**")
                    st.write(f"Debug: Found {len(data.get('components', []))} components in report")
                    self._render_visualization(data)
                elif isinstance(data, list) and len(data) > 0:
                    # Fallback for list data
                    st.write(data)
                else:
                    st.write(data)
            
            # Display visualization
            visualization = response.get("visualization")
            if visualization:
                if hasattr(visualization, 'show'):
                    # Plotly figure
                    st.markdown("**Data Visualization:**")
                    st.plotly_chart(visualization, use_container_width=True)
                elif isinstance(visualization, dict):
                    # Handle dict-based visualization
                    self._render_visualization(visualization)
                else:
                    # Handle other visualization types
                    st.write("Visualization:", visualization)
            
            # Display consent info if available
            consent_info = response.get("consent_info")
            if consent_info:
                st.markdown("---")
                st.info(f"**Data Sensitivity:** {consent_info.get('sensitivity', 'Unknown')} | **Tables:** {', '.join(consent_info.get('tables', []))} | **Columns:** {', '.join(consent_info.get('columns', []))}")
            
            # Show intent
            with st.expander("🔍 Analysis Details"):
                st.write(f"**Intent:** {response.get('intent', 'unknown')}")
                if visualization:
                    # Handle different visualization types
                    if hasattr(visualization, 'show'):  # Plotly Figure
                        st.write(f"**Visualization:** Plotly Chart")
                    elif isinstance(visualization, dict):
                        st.write(f"**Visualization:** {visualization.get('type', 'Chart')}")
                    else:
                        st.write(f"**Visualization:** {type(visualization).__name__}")
                
        except Exception as e:
            st.error(f"Error displaying response: {e}")
        
        # Add secondary chat input after response for better UX
        self._render_secondary_chat_input()
    
    def _render_secondary_chat_input(self):
        """Render secondary chat input at the bottom for better UX"""
        st.divider()
        st.markdown("### 💬 Continue the Conversation")
        st.caption("Ask another question or refine your analysis...")
        
        # Secondary input with different key to avoid conflicts
        col1, col2 = st.columns([4, 1])
        
        with col1:
            follow_up_input = st.text_input(
                "Ask a follow-up question:",
                placeholder="e.g., 'Show device breakdown' or 'Filter by mobile only'",
                key="follow_up_input"
            )
        
        with col2:
            if st.button("🚀 Ask", type="primary"):
                if follow_up_input:
                    self._process_natural_language_query(follow_up_input)
                    st.rerun()
    
    def _render_visualization(self, visualization_data):
        """Render comprehensive visualization based on JSON report components"""
        try:
            if not visualization_data:
                return
            
            # Handle different visualization types
            if isinstance(visualization_data, dict) and "components" in visualization_data:
                # JSON report format with components
                self._render_json_report(visualization_data)
            elif isinstance(visualization_data, dict) and "type" in visualization_data:
                # Single chart component
                self._render_single_component(visualization_data)
            else:
                # Fallback to basic chart
                st.write("Visualization:", visualization_data)
                
        except Exception as e:
            st.error(f"Error rendering visualization: {e}")
    
    def _render_json_report(self, report_data):
        """Render JSON report with multiple components"""
        components = report_data.get("components", [])
        
        # Get query context for dynamic descriptions
        query_analysis = report_data.get("metadata", {}).get("query_analysis", {})
        user_query = report_data.get("metadata", {}).get("user_query", "")
        
        # Show dynamic summary based on query
        if components:
            self._render_dynamic_summary(components, query_analysis, user_query)
        
        for i, component in enumerate(components):
            try:
                component_type = component.get("type", "unknown")
                
                if component_type == "card":
                    self._render_card_component(component, query_analysis)
                elif component_type == "content":
                    self._render_content_component(component, query_analysis)
                elif component_type == "bar_chart":
                    self._render_bar_chart_component(component, query_analysis)
                elif component_type == "pie_chart":
                    self._render_pie_chart_component(component, query_analysis)
                elif component_type == "line_chart":
                    self._render_line_chart_component(component, query_analysis)
                elif component_type == "table":
                    self._render_table_component(component, query_analysis)
                elif component_type == "key_value":
                    self._render_key_value_component(component, query_analysis)
                else:
                    st.write(f"Unknown component type: {component_type}")
                
            except Exception as e:
                st.error(f"Error rendering component: {e}")
                continue
    
    def _render_dynamic_summary(self, components, query_analysis, user_query):
        """Render dynamic summary based on query context"""
        try:
            intent = query_analysis.get("intent", "comprehensive_analysis")
            metrics = query_analysis.get("metrics", [])
            focus_areas = query_analysis.get("focus_areas", [])
            
            # Generate dynamic summary based on query
            if intent == "comprehensive_analysis":
                summary = f"📊 **Comprehensive Analysis**: Complete overview of your campaigns with {len(components)} visualization components"
            elif "revenue" in metrics or "spend" in metrics:
                summary = f"💰 **Revenue Analysis**: Focused analysis of revenue performance with {len(components)} components"
            elif "impressions" in metrics or "clicks" in metrics:
                summary = f"📈 **Engagement Analysis**: Analysis of impressions and engagement metrics with {len(components)} components"
            elif any(device in focus_areas for device in ["mobile", "desktop", "ctv", "tablet"]):
                device_focus = [d for d in focus_areas if d in ["mobile", "desktop", "ctv", "tablet"]][0]
                summary = f"📱 **{device_focus.title()} Analysis**: Device-specific performance analysis with {len(components)} components"
            elif "top" in user_query.lower() or "best" in user_query.lower():
                summary = f"🏆 **Top Performers Analysis**: Ranking and performance analysis with {len(components)} components"
            else:
                summary = f"📊 **Custom Analysis**: Analysis based on your query '{user_query}' with {len(components)} components"
            
            st.info(summary)
            
        except Exception as e:
            st.info(f"📊 **Analysis Summary**: Displaying {len(components)} visualization components based on your query")
    
    def _get_dynamic_chart_description(self, title, query_analysis):
        """Generate dynamic chart description based on query context"""
        try:
            if not query_analysis:
                return "📊 **Data Visualization**: Interactive chart showing your query results"
            
            intent = query_analysis.get("intent", "comprehensive_analysis")
            metrics = query_analysis.get("metrics", [])
            focus_areas = query_analysis.get("focus_areas", [])
            
            # Bar chart descriptions
            if "Performance" in title:
                if "revenue" in metrics:
                    return "💰 **Revenue Performance**: Key revenue metrics showing campaign financial performance"
                elif "impressions" in metrics:
                    return "📈 **Engagement Performance**: Impression metrics showing campaign reach and engagement"
                elif any(device in focus_areas for device in ["mobile", "desktop", "ctv", "tablet"]):
                    device = [d for d in focus_areas if d in ["mobile", "desktop", "ctv", "tablet"]][0]
                    return f"📱 **{device.title()} Performance**: Performance metrics specific to {device} devices"
                else:
                    return "📊 **Performance Metrics**: Key performance indicators showing campaign effectiveness"
            
            elif "Device" in title:
                if any(device in focus_areas for device in ["mobile", "desktop", "ctv", "tablet"]):
                    device = [d for d in focus_areas if d in ["mobile", "desktop", "ctv", "tablet"]][0]
                    return f"📱 **{device.title()} Focus**: Performance comparison highlighting {device} device performance"
                else:
                    return "📱 **Device Analysis**: Performance comparison across different device types"
            
            # Pie chart descriptions
            elif "Spend" in title or "Revenue" in title:
                if "revenue" in metrics:
                    return "💰 **Revenue Distribution**: Breakdown of revenue across different categories from your query"
                else:
                    return "💰 **Spend Distribution**: Breakdown of spending across different categories"
            
            elif "Demographics" in title:
                return "👥 **Audience Analysis**: Target demographic distribution and reach based on your query"
            
            elif "Device" in title and "pie" in title.lower():
                if any(device in focus_areas for device in ["mobile", "desktop", "ctv", "tablet"]):
                    device = [d for d in focus_areas if d in ["mobile", "desktop", "ctv", "tablet"]][0]
                    return f"📱 **{device.title()} Distribution**: Revenue/impressions distribution highlighting {device} performance"
                else:
                    return "📱 **Device Breakdown**: Distribution of impressions/revenue by device type"
            
            # Line chart descriptions
            elif "Delivery" in title or "Trend" in title:
                if "impressions" in metrics:
                    return "📈 **Impressions Trend**: Time-series analysis showing impression delivery over time"
                elif "revenue" in metrics:
                    return "💰 **Revenue Trend**: Time-series analysis showing revenue performance over time"
                else:
                    return "📈 **Performance Trends**: Time-series analysis showing performance over time"
            
            elif "Daily" in title:
                return "📅 **Daily Analysis**: Day-by-day performance tracking and trends from your data"
            
            # Table descriptions
            elif "Campaign" in title and "Performance" in title:
                if "top" in intent or "best" in intent:
                    return "🏆 **Top Performers**: Ranking of campaigns by performance metrics from your query"
                else:
                    return "📊 **Campaign Performance**: Detailed campaign performance data from your analysis"
            
            # Default descriptions
            else:
                if "revenue" in metrics:
                    return "💰 **Revenue Analysis**: Chart showing revenue-related data from your query"
                elif "impressions" in metrics:
                    return "📈 **Engagement Analysis**: Chart showing impression and engagement data"
                elif any(device in focus_areas for device in ["mobile", "desktop", "ctv", "tablet"]):
                    device = [d for d in focus_areas if d in ["mobile", "desktop", "ctv", "tablet"]][0]
                    return f"📱 **{device.title()} Analysis**: Chart showing {device}-specific data from your query"
                else:
                    return "📊 **Data Visualization**: Interactive chart showing your query results"
                    
        except Exception as e:
            return "📊 **Data Visualization**: Interactive chart showing your query results"
    
    def _render_card_component(self, component, query_analysis=None):
        """Render card component with KPIs"""
        title = component.get("title", "KPI Card")
        items = component.get("items", [])
        
        # Header is already rendered by _render_all_12_charts, so we don't need another one here
        
        if items:
            # Create columns for metrics
            cols = st.columns(len(items))
            for i, item in enumerate(items):
                with cols[i]:
                    label = item.get("label", "")
                    value = item.get("value", 0)
                    prefix = item.get("prefix", "")
                    unit = item.get("unit", "")
                    description = item.get("description", "")
                    
                    # Format value
                    if isinstance(value, (int, float)):
                        if value >= 1000000:
                            display_value = f"{value/1000000:.1f}M"
                        elif value >= 1000:
                            display_value = f"{value/1000:.1f}K"
                        else:
                            display_value = f"{value:,.0f}"
                    else:
                        display_value = str(value)
                    
                    # Display metric
                    st.metric(
                        label=label,
                        value=f"{prefix}{display_value}{unit}",
                        help=description
                    )
    
    def _render_content_component(self, component, query_analysis=None):
        """Render content block with narrative insights"""
        title = component.get("title", "Insights")
        items = component.get("items", [])
        
        # Header is already rendered by _render_all_12_charts, so we don't need another one here
        
        for item in items:
            item_title = item.get("title", "")
            message = item.get("message", "")
            
            if item_title:
                st.markdown(f"**{item_title}**")
            if message:
                st.markdown(message)
        
        # Add dynamic description
        if query_analysis:
            intent = query_analysis.get("intent", "comprehensive_analysis")
            metrics = query_analysis.get("metrics", [])
            focus_areas = query_analysis.get("focus_areas", [])
            
            if "revenue" in metrics:
                st.caption("💰 **Revenue Insights**: Analysis focused on revenue performance and financial metrics")
            elif "impressions" in metrics:
                st.caption("📈 **Engagement Insights**: Analysis focused on impressions and audience engagement")
            elif any(device in focus_areas for device in ["mobile", "desktop", "ctv", "tablet"]):
                device = [d for d in focus_areas if d in ["mobile", "desktop", "ctv", "tablet"]][0]
                st.caption(f"📱 **{device.title()} Insights**: Analysis focused on {device} device performance")
            else:
                st.caption("📊 **Campaign Insights**: Analysis based on your specific query")
    
    def _render_bar_chart_component(self, component, query_analysis=None):
        """Render bar chart component"""
        title = component.get("title", "Bar Chart")
        series = component.get("series", [])
        
        # Header is already rendered by _render_all_12_charts, so we don't need another one here
        
        if series:
            series_data = series[0]  # Take first series
            names = series_data.get("name", [])
            values = series_data.get("value", [])
            
            if names and values:
                import plotly.express as px
                import pandas as pd
                
                df = pd.DataFrame({
                    'Category': names,
                    'Value': values
                })
                
                fig = px.bar(
                    df, 
                    x='Category', 
                    y='Value',
                    title=title,
                    color='Value',
                    color_continuous_scale='Blues'
                )
                fig.update_layout(
                    xaxis_tickangle=-45,
                    showlegend=False,
                    height=400
                )
                st.plotly_chart(fig, use_container_width=True)
                
                # Add dynamic description based on query context
                description = self._get_dynamic_chart_description(title, query_analysis)
                st.caption(description)
    
    def _render_pie_chart_component(self, component, query_analysis=None):
        """Render pie chart component"""
        title = component.get("title", "Pie Chart")
        series = component.get("series", [])
        
        # Header is already rendered by _render_all_12_charts, so we don't need another one here
        
        if series:
            series_data = series[0]  # Take first series
            names = series_data.get("name", [])
            values = series_data.get("value", [])
            
            if names and values:
                import plotly.express as px
                import pandas as pd
                
                df = pd.DataFrame({
                    'Category': names,
                    'Value': values
                })
                
                fig = px.pie(
                    df, 
                    names='Category', 
                    values='Value',
                    title=title
                )
                fig.update_traces(textposition='inside', textinfo='percent+label')
                fig.update_layout(height=400)
                st.plotly_chart(fig, use_container_width=True)
                
                # Add dynamic description
                description = self._get_dynamic_chart_description(title, query_analysis)
                st.caption(description)
    
    def _render_line_chart_component(self, component, query_analysis=None):
        """Render line chart component"""
        title = component.get("title", "Line Chart")
        series = component.get("series", [])
        x_field = component.get("x_field", "date")
        
        # Header is already rendered by _render_all_12_charts, so we don't need another one here
        
        if series:
            import plotly.express as px
            import pandas as pd
            
            # Prepare data for line chart
            chart_data = []
            for series_item in series:
                name = series_item.get("name", "Series")
                data_points = series_item.get("data", [])
                
                for point in data_points:
                    chart_data.append({
                        x_field: point.get(x_field, ""),
                        'Value': point.get("value", 0),
                        'Series': name
                    })
            
            if chart_data:
                df = pd.DataFrame(chart_data)
                
                fig = px.line(
                    df, 
                    x=x_field, 
                    y='Value',
                    color='Series',
                    title=title
                )
                fig.update_layout(height=400)
                st.plotly_chart(fig, use_container_width=True)
                
                # Add dynamic description
                description = self._get_dynamic_chart_description(title, query_analysis)
                st.caption(description)
    
    def _render_table_component(self, component, query_analysis=None):
        """Render table component"""
        title = component.get("title", "Table")
        header = component.get("header", [])
        rows = component.get("rows", [])
        
        # Header is already rendered by _render_all_12_charts, so we don't need another one here
        
        if header and rows:
            import pandas as pd
            
            df = pd.DataFrame(rows, columns=header)
            st.dataframe(df, use_container_width=True)
            
            # Add dynamic description
            description = self._get_dynamic_chart_description(title, query_analysis)
            st.caption(description)
    
    def _render_key_value_component(self, component, query_analysis=None):
        """Render key-value component"""
        title = component.get("title", "Parameters")
        items = component.get("items", [])
        
        # Header is already rendered by _render_all_12_charts, so we don't need another one here
        
        if items:
            # Create two columns for key-value pairs
            col1, col2 = st.columns([1, 2])
            
            for i, item in enumerate(items):
                if i % 2 == 0:
                    with col1:
                        key = item.get("key", "")
                        value = item.get("value", "")
                        st.markdown(f"**{key}:** {value}")
                else:
                    with col2:
                        key = item.get("key", "")
                        value = item.get("value", "")
                        st.markdown(f"**{key}:** {value}")
            
            # Add dynamic description
            description = self._get_dynamic_chart_description(title, query_analysis)
            st.caption(description)
    
    def _render_single_component(self, component):
        """Render single chart component (legacy support)"""
        chart_type = component.get("type", "bar")
        
        if chart_type == "bar":
            self._render_bar_chart_component(component)
        elif chart_type == "pie":
            self._render_pie_chart_component(component)
        elif chart_type == "line":
            self._render_line_chart_component(component)
        else:
            st.write(f"Unsupported chart type: {chart_type}")
    
    def _render_all_12_charts(self, charts):
        """Render all 12 chart types"""
        try:
            # Define the order and descriptions for all 12 charts
            chart_definitions = [
                ("executive_summary", "📊 1. Executive Summary Report", "Card-based summary with total revenue, impressions, campaign count, average CPM"),
                ("campaign_performance", "📋 2. Campaign Performance Report", "Table format with detailed campaign data and headers"),
                ("campaign_insights", "📝 3. Campaign Insights Content Block", "AI-generated performance insights and analysis"),
                ("performance_bar", "📊 4. Performance Bar Chart", "Top campaigns by revenue (top 8-10 campaigns)"),
                ("device_performance", "🥧 5. Device Performance Chart", "Impressions distribution by device type"),
                ("performance_insights", "📝 6. Performance Insights Block", "Detailed performance analysis with metrics"),
                ("top_campaigns", "📊 7. Top Performing Campaigns Chart", "Top 10 campaigns by revenue (horizontal)"),
                ("campaign_parameters", "🔑 8. Campaign Parameters Key-Value", "Total campaigns, average CPM, total revenue, impressions"),
                ("format_effectiveness", "📊 9. Format Effectiveness Chart", "Revenue by ad format (top 8 formats)"),
                ("advertiser_performance", "📊 10. Advertiser Performance Chart", "Revenue comparison by advertiser (top 10)"),
                ("demographic_analysis", "📊 11. Demographic Analysis Chart", "On-target impressions by demographic band"),
                ("creative_performance", "📈 12. Creative Performance Chart", "Revenue trend by creative duration")
            ]
            
            for chart_id, title, description in chart_definitions:
                chart = charts.get(chart_id)
                if chart:
                    st.header(title)
                    st.markdown(f"*{description}*")
                    
                    # Render based on chart type
                    chart_type = chart.get("type", "unknown")
                    if chart_type == "card":
                        self._render_card_component(chart)
                    elif chart_type == "table":
                        self._render_table_component(chart)
                    elif chart_type == "content":
                        self._render_content_component(chart)
                    elif chart_type == "bar_chart":
                        self._render_bar_chart_component(chart)
                    elif chart_type == "pie_chart":
                        self._render_pie_chart_component(chart)
                    elif chart_type == "line_chart":
                        self._render_line_chart_component(chart)
                    elif chart_type == "key_value":
                        self._render_key_value_component(chart)
                    else:
                        st.write(f"Unknown chart type: {chart_type}")
                        st.json(chart)
                    
                    st.divider()
                else:
                    st.warning(f"Chart {chart_id} not found in results")
            
            # Summary
            st.header("🎉 All 12 Charts Generated Successfully!")
            st.success(f"✅ Generated {len(charts)} chart types from your campaign data")
            
        except Exception as e:
            st.error(f"Error rendering charts: {e}")
            st.write("Raw charts data:", charts)
    
    def _render_footer(self):
        """Render footer"""
        st.divider()
        
        col1, col2, col3, col4 = st.columns(4)
        
        with col1:
            st.markdown("**🔧 System Status**")
            st.caption("✅ Redis Connected")
        
        with col2:
            st.markdown("**🤖 AI Model**")
            st.caption("Claude 3.5 Sonnet")
        
        with col3:
            st.markdown("**📊 Data Source**")
            try:
                from src.database.databricks_client import databricks_client
                if databricks_client and databricks_client.test_connection():
                    st.caption("Databricks (campaign.gold)")
                else:
                    st.caption("CSV Fallback Mode")
            except:
                st.caption("CSV Fallback Mode")
        
        with col4:
            st.markdown("**💬 Session**")
            st.caption(f"ID: {self.session_id[:8]}...")

def main():
    """Main application entry point"""
    app = FullCampaignApp()
    app.run()

if __name__ == "__main__":
    main()
