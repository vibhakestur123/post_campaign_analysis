"""
LangGraph Workflow Nodes
Individual processing nodes for the workflow
"""

import logging
from typing import Dict, Any, List, Optional
from langchain_anthropic import ChatAnthropic
from langchain.schema import HumanMessage, SystemMessage
import os
from dotenv import load_dotenv

load_dotenv()

logger = logging.getLogger(__name__)

class WorkflowNodes:
    """Collection of workflow processing nodes"""
    
    def __init__(self):
        self.llm = ChatAnthropic(
            model="claude-3-5-sonnet-20241022",
            api_key=os.getenv("ANTHROPIC_API_KEY"),
            temperature=0.1
        )
    
    def intent_classifier_node(self, state: Dict[str, Any]) -> Dict[str, Any]:
        """Classify user intent and determine workflow path"""
        try:
            user_input = state.get("user_input", "")
            context = state.get("context", "")
            
            system_prompt = """
            You are an intent classifier for a campaign analysis chatbot. 
            Classify the user's intent into one of these categories:
            
            1. "show_campaigns" - User wants to see campaign data (e.g., "show my campaigns", "list campaigns", "what campaigns do I have", "display campaigns")
            2. "top_campaigns" - User wants top performing campaigns (e.g., "top 5 campaigns", "best campaigns", "highest performing", "top performers")
            3. "generate_report" - User wants a structured report (e.g., "generate report", "create report", "make a report")
            4. "chart_conversion" - User wants to convert chart types (e.g., "convert to pie chart", "change to bar chart", "make it a line chart")
            5. "search_campaigns" - User wants to search for specific campaigns (e.g., "find campaign X", "search for Y", "look for campaign")
            6. "campaign_details" - User wants detailed info about specific campaign (e.g., "details for campaign X", "tell me about campaign Y")
            7. "analytics_query" - User wants analytical insights (e.g., "compare performance", "analyze trends", "what's the performance", "how are we doing", "show me revenue", "impressions data", "click data", "performance metrics")
            8. "data_query" - Any other data-related query (e.g., "show me data", "what data do we have", "campaign performance", "revenue analysis", "impression analysis")
            9. "general_chat" - General conversation or unclear intent
            
            IMPORTANT: If the user mentions ANY data-related terms like "data", "campaign", "revenue", "impression", "click", "performance", "analysis", "metrics", "results", "numbers", "statistics" - classify as "data_query" or the most specific intent.
            
            Return only the intent category name.
            """
            
            user_prompt = f"""
            User Input: {user_input}
            Context: {context}
            
            Classify the intent:
            """
            
            messages = [
                SystemMessage(content=system_prompt),
                HumanMessage(content=user_prompt)
            ]
            
            response = self.llm.invoke(messages)
            intent = response.content.strip().lower()
            
            # Validate intent
            valid_intents = [
                "show_campaigns", "top_campaigns", "generate_report", 
                "chart_conversion", "search_campaigns", "campaign_details",
                "analytics_query", "data_query", "general_chat"
            ]
            
            if intent not in valid_intents:
                intent = "general_chat"
            
            state["intent"] = intent
            state["intent_confidence"] = 0.9  # High confidence for now
            
            logger.info(f"Intent classified as: {intent}")
            return state
            
        except Exception as e:
            logger.error(f"Error in intent classification: {e}")
            state["intent"] = "general_chat"
            state["intent_confidence"] = 0.1
            return state
    
    def consent_check_node(self, state: Dict[str, Any]) -> Dict[str, Any]:
        """Check if user consent is required and available"""
        try:
            intent = state.get("intent", "")
            user_input = state.get("user_input", "")
            
            # Define consent requirements for different intents
            consent_requirements = {
                "show_campaigns": "basic",
                "top_campaigns": "basic", 
                "search_campaigns": "basic",
                "campaign_details": "sensitive",
                "generate_report": "sensitive",
                "analytics_query": "sensitive",
                "chart_conversion": "basic",
                "general_chat": "none"
            }
            
            required_consent = consent_requirements.get(intent, "none")
            
            # Check for sensitive data keywords
            sensitive_keywords = ["revenue", "cost", "profit", "budget", "spend", "margin"]
            if any(keyword in user_input.lower() for keyword in sensitive_keywords):
                required_consent = "sensitive"
            
            state["required_consent"] = required_consent
            state["consent_required"] = required_consent != "none"
            
            # Get current consent status (this would come from session manager)
            current_consent = state.get("current_consent", "none")
            state["consent_granted"] = self._check_consent_level(current_consent, required_consent)
            
            logger.info(f"Consent check - Required: {required_consent}, Granted: {state['consent_granted']}")
            return state
            
        except Exception as e:
            logger.error(f"Error in consent check: {e}")
            state["consent_required"] = True
            state["consent_granted"] = False
            return state
    
    def _check_consent_level(self, current: str, required: str) -> bool:
        """Check if current consent level meets requirements"""
        consent_hierarchy = {"none": 0, "basic": 1, "sensitive": 2}
        current_level = consent_hierarchy.get(current, 0)
        required_level = consent_hierarchy.get(required, 0)
        return current_level >= required_level
    
    def query_generation_node(self, state: Dict[str, Any]) -> Dict[str, Any]:
        """Generate SQL query from user input"""
        try:
            from src.agents.query_agent import query_agent
            
            user_input = state.get("user_input", "")
            context = state.get("context", "")
            
            # Generate SQL query
            query_result = query_agent.generate_sql_query(user_input, context)
            
            state["sql_query"] = query_result.get("sql_query")
            state["query_success"] = query_result.get("success", False)
            state["query_error"] = query_result.get("error")
            state["query_type"] = query_result.get("query_type", "unknown")
            
            logger.info(f"Query generated: {state['query_success']}")
            return state
            
        except Exception as e:
            logger.error(f"Error in query generation: {e}")
            state["query_success"] = False
            state["query_error"] = str(e)
            return state
    
    def data_retrieval_node(self, state: Dict[str, Any]) -> Dict[str, Any]:
        """Execute SQL query and retrieve data"""
        try:
            from src.database.databricks_client import databricks_client
            
            sql_query = state.get("sql_query")
            if not sql_query:
                state["data_success"] = False
                state["data_error"] = "No SQL query provided"
                return state
            
            # Check if databricks client is available
            if databricks_client is None:
                state["data_success"] = False
                state["data_error"] = "Databricks client not available"
                return state
            
            # Execute query
            success, df, error = databricks_client.execute_query(sql_query)
            
            state["data_success"] = success
            state["data_error"] = error
            state["dataframe"] = df
            state["row_count"] = len(df) if df is not None else 0
            
            logger.info(f"Data retrieval: {success}, Rows: {state['row_count']}")
            return state
            
        except Exception as e:
            logger.error(f"Error in data retrieval: {e}")
            state["data_success"] = False
            state["data_error"] = str(e)
            return state
    
    def report_generation_node(self, state: Dict[str, Any]) -> Dict[str, Any]:
        """Generate structured JSON report"""
        try:
            from src.templates.report_templates import ReportGenerator
            
            intent = state.get("intent", "")
            dataframe = state.get("dataframe")
            user_input = state.get("user_input", "")
            
            if intent != "generate_report" or dataframe is None:
                state["report_success"] = False
                state["report_error"] = "Report generation not applicable"
                return state
            
            # Generate report using template
            report_generator = ReportGenerator()
            report = report_generator.generate_report(dataframe, user_input)
            
            state["report_success"] = True
            state["report_data"] = report
            state["report_type"] = "json"
            
            logger.info("Report generated successfully")
            return state
            
        except Exception as e:
            logger.error(f"Error in report generation: {e}")
            state["report_success"] = False
            state["report_error"] = str(e)
            return state
    
    def chart_conversion_node(self, state: Dict[str, Any]) -> Dict[str, Any]:
        """Handle chart type conversions"""
        try:
            from src.templates.chart_templates import ChartConverter
            
            intent = state.get("intent", "")
            user_input = state.get("user_input", "")
            dataframe = state.get("dataframe")
            
            if intent != "chart_conversion" or dataframe is None:
                state["chart_success"] = False
                state["chart_error"] = "Chart conversion not applicable"
                return state
            
            # Convert chart type
            chart_converter = ChartConverter()
            chart_config = chart_converter.convert_chart(dataframe, user_input)
            
            state["chart_success"] = True
            state["chart_config"] = chart_config
            state["chart_type"] = chart_config.get("type", "unknown")
            
            logger.info(f"Chart converted to: {state['chart_type']}")
            return state
            
        except Exception as e:
            logger.error(f"Error in chart conversion: {e}")
            state["chart_success"] = False
            state["chart_error"] = str(e)
            return state
    
    def response_formatter_node(self, state: Dict[str, Any]) -> Dict[str, Any]:
        """Format final response based on intent and results"""
        try:
            intent = state.get("intent", "")
            dataframe = state.get("dataframe")
            report_data = state.get("report_data")
            chart_config = state.get("chart_config")
            
            response = {
                "intent": intent,
                "success": True,
                "message": "",
                "data": None,
                "visualization": None,
                "metadata": {}
            }
            
            if intent == "show_campaigns":
                response["message"] = f"Found {len(dataframe)} campaigns"
                response["data"] = dataframe.to_dict('records') if dataframe is not None else []
                response["metadata"]["row_count"] = len(dataframe) if dataframe is not None else 0
                
            elif intent == "top_campaigns":
                response["message"] = f"Top {len(dataframe)} performing campaigns"
                response["data"] = dataframe.to_dict('records') if dataframe is not None else []
                response["metadata"]["row_count"] = len(dataframe) if dataframe is not None else 0
                
            elif intent == "generate_report":
                response["message"] = "Report generated successfully"
                response["data"] = report_data
                response["metadata"]["report_type"] = "json"
                
            elif intent == "chart_conversion":
                response["message"] = f"Chart converted to {chart_config.get('type', 'unknown')}"
                response["visualization"] = chart_config
                response["metadata"]["chart_type"] = chart_config.get("type", "unknown")
                
            elif intent == "search_campaigns":
                response["message"] = f"Found {len(dataframe)} matching campaigns"
                response["data"] = dataframe.to_dict('records') if dataframe is not None else []
                response["metadata"]["row_count"] = len(dataframe) if dataframe is not None else 0
                
            elif intent == "campaign_details":
                response["message"] = "Campaign details retrieved"
                response["data"] = dataframe.to_dict('records') if dataframe is not None else []
                response["metadata"]["row_count"] = len(dataframe) if dataframe is not None else 0
                
            elif intent == "analytics_query":
                response["message"] = "Analytics query completed"
                response["data"] = dataframe.to_dict('records') if dataframe is not None else []
                response["metadata"]["row_count"] = len(dataframe) if dataframe is not None else 0
                
            else:  # general_chat
                response["message"] = "I understand you're asking about campaign analysis. Could you be more specific?"
                response["data"] = []
                response["metadata"]["suggestion"] = "Try asking for 'top 5 campaigns' or 'show my campaigns'"
            
            state["response"] = response
            logger.info(f"Response formatted for intent: {intent}")
            return state
            
        except Exception as e:
            logger.error(f"Error in response formatting: {e}")
            state["response"] = {
                "intent": "error",
                "success": False,
                "message": f"Error processing request: {str(e)}",
                "data": None,
                "visualization": None,
                "metadata": {}
            }
            return state
    
    def error_handler_node(self, state: Dict[str, Any]) -> Dict[str, Any]:
        """Handle errors and provide fallback responses"""
        try:
            errors = []
            
            # Collect all errors
            if not state.get("consent_granted", True):
                errors.append("Consent required for this operation")
            
            if not state.get("query_success", True):
                errors.append(f"Query error: {state.get('query_error', 'Unknown error')}")
            
            if not state.get("data_success", True):
                errors.append(f"Data error: {state.get('data_error', 'Unknown error')}")
            
            if not state.get("report_success", True) and state.get("intent") == "generate_report":
                errors.append(f"Report error: {state.get('report_error', 'Unknown error')}")
            
            if not state.get("chart_success", True) and state.get("intent") == "chart_conversion":
                errors.append(f"Chart error: {state.get('chart_error', 'Unknown error')}")
            
            if errors:
                state["response"] = {
                    "intent": "error",
                    "success": False,
                    "message": "Multiple errors occurred",
                    "errors": errors,
                    "data": None,
                    "visualization": None,
                    "metadata": {"error_count": len(errors)}
                }
            
            return state
            
        except Exception as e:
            logger.error(f"Error in error handler: {e}")
            state["response"] = {
                "intent": "error",
                "success": False,
                "message": f"Critical error: {str(e)}",
                "data": None,
                "visualization": None,
                "metadata": {}
            }
            return state

# Global workflow nodes instance
workflow_nodes = WorkflowNodes()
