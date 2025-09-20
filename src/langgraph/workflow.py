"""
Simplified Campaign Analysis Workflow
Orchestrates the complete chatbot workflow without LangGraph complexity
"""

import logging
from typing import Dict, Any, List, Optional
from .nodes import workflow_nodes
from .simple_consent import SimpleConsentWorkflow

logger = logging.getLogger(__name__)

class CampaignAnalysisWorkflow:
    """Simplified workflow for campaign analysis chatbot"""
    
    def __init__(self, anthropic_api_key: str):
        self.nodes = workflow_nodes
        self.consent_workflow = SimpleConsentWorkflow(anthropic_api_key)
    
    def _build_workflow(self):
        """Build simplified workflow without LangGraph"""
        try:
            # Simplified workflow - just initialize components
            logger.info("Simplified workflow initialized")
            
        except Exception as e:
            logger.error(f"Error building workflow: {e}")
            raise
    
    def _route_after_intent(self, state: Dict[str, Any]) -> str:
        """Route after intent classification"""
        try:
            intent = state.get("intent", "general_chat")
            
            if intent == "general_chat":
                return "format_response"
            else:
                return "check_consent"
                
        except Exception as e:
            logger.error(f"Error in intent routing: {e}")
            return "format_response"
    
    def _route_after_report(self, state: Dict[str, Any]) -> str:
        """Route after report generation"""
        try:
            if state.get("report_success", False):
                return "format_response"
            else:
                return "handle_error"
                
        except Exception as e:
            logger.error(f"Error in report routing: {e}")
            return "handle_error"
    
    def _route_after_chart(self, state: Dict[str, Any]) -> str:
        """Route after chart conversion"""
        try:
            if state.get("chart_success", False):
                return "format_response"
            else:
                return "handle_error"
                
        except Exception as e:
            logger.error(f"Error in chart routing: {e}")
            return "handle_error"
    
    def _route_after_consent(self, state: Dict[str, Any]) -> str:
        """Route after consent request"""
        try:
            consent_granted = state.get("consent_granted", False)
            
            if consent_granted:
                return "generate_query"
            else:
                return "format_response"
                
        except Exception as e:
            logger.error(f"Error in consent routing: {e}")
            return "format_response"
    
    def _route_after_error(self, state: Dict[str, Any]) -> str:
        """Route after error handling"""
        try:
            # Always end after error handling
            return "format_response"
            
        except Exception as e:
            logger.error(f"Error in error routing: {e}")
            return "format_response"
    
    def _request_consent_node(self, state: Dict[str, Any]) -> Dict[str, Any]:
        """Handle consent request using LangGraph consent workflow"""
        try:
            query_sql = state.get("generated_query", "")
            user_response = state.get("user_consent_response", "")
            
            # Process consent through LangGraph workflow
            consent_result = self.consent_workflow.process_consent_request(
                query_sql=query_sql,
                user_response=user_response
            )
            
            # Update state with consent result
            state["consent_status"] = consent_result["consent_status"]
            state["consent_granted"] = consent_result["execution_allowed"]
            state["consent_reason"] = consent_result["consent_reason"]
            state["data_sensitivity"] = consent_result["data_sensitivity"]
            state["required_tables"] = consent_result["required_tables"]
            state["required_columns"] = consent_result["required_columns"]
            state["alternative_suggestions"] = consent_result["alternative_suggestions"]
            state["query_intent"] = consent_result["query_intent"]
            
            # If consent is pending, we need user interaction
            if consent_result["consent_status"] == "pending":
                state["consent_required"] = True
                state["consent_message"] = consent_result["consent_reason"]
            else:
                state["consent_required"] = False
            
            logger.info(f"Consent processed: {consent_result['consent_status']}")
            return state
            
        except Exception as e:
            logger.error(f"Error in consent request: {e}")
            state["consent_granted"] = False
            state["consent_status"] = "error"
            state["consent_reason"] = f"Error processing consent: {e}"
            return state
    
    def process_query(self, user_input: str, session_id: str, context: Optional[str] = None) -> Dict[str, Any]:
        """Process a user query through the simplified workflow"""
        try:
            # Initialize state
            state = {
                "user_input": user_input,
                "session_id": session_id,
                "context": context or "",
                "timestamp": self._get_timestamp()
            }
            
            # Step 1: Classify intent
            state = self.nodes.intent_classifier_node(state)
            intent = state.get("intent", "general_chat")
            
            # Step 2: Check consent for data queries
            data_intents = ["show_campaigns", "top_campaigns", "campaign_analysis", "analytics_query", "generate_report", "data_query"]
            if intent in data_intents:
                state = self.nodes.consent_check_node(state)
                if not state.get("consent_granted", False):
                    return {
                        "success": True,
                        "response": {
                            "intent": intent,
                            "success": False,
                            "message": "Consent required for data access",
                            "data": None,
                            "visualization": None,
                            "metadata": {"requires_consent": True}
                        }
                    }
                
                # Step 3: Generate SQL query
                state = self.nodes.query_generation_node(state)
                if not state.get("query_success", False):
                    return {
                        "success": False,
                        "error": state.get("query_error", "Query generation failed"),
                        "response": {
                            "intent": intent,
                            "success": False,
                            "message": f"Query generation failed: {state.get('query_error', 'Unknown error')}",
                            "data": None,
                            "visualization": None,
                            "metadata": {}
                        }
                    }
                
                # Step 4: Retrieve data (this will be handled by the main app)
                state["data_success"] = True  # Placeholder - actual execution in app
                
                # Step 5: Format response
                state = self.nodes.response_formatter_node(state)
                
                return {
                    "success": True,
                    "response": state.get("response", {}),
                    "sql_query": state.get("sql_query"),
                    "metadata": {
                        "session_id": session_id,
                        "intent": intent,
                        "processing_time": self._get_timestamp()
                    }
                }
            else:
                # Handle non-data queries
                state = self.nodes.response_formatter_node(state)
                return {
                    "success": True,
                    "response": state.get("response", {}),
                    "metadata": {
                        "session_id": session_id,
                        "intent": intent,
                        "processing_time": self._get_timestamp()
                    }
                }
            
        except Exception as e:
            logger.error(f"Error processing query: {e}")
            return {
                "success": False,
                "error": str(e),
                "response": {
                    "intent": "error",
                    "success": False,
                    "message": f"Error processing request: {str(e)}",
                    "data": None,
                    "visualization": None,
                    "metadata": {}
                }
            }
    
    def _get_timestamp(self) -> str:
        """Get current timestamp"""
        from datetime import datetime
        return datetime.now().isoformat()
    
    def _get_executed_nodes(self, result: Dict[str, Any]) -> List[str]:
        """Get list of executed nodes"""
        # This would be populated by LangGraph execution tracking
        # For now, return a placeholder
        return ["classify_intent", "check_consent", "generate_query", "retrieve_data", "format_response"]
    
    def get_workflow_status(self) -> Dict[str, Any]:
        """Get workflow status and health"""
        try:
            return {
                "status": "healthy",
                "nodes_count": 0,  # Simplified
                "memory_enabled": False,  # Simplified
                "last_updated": self._get_timestamp()
            }
        except Exception as e:
            logger.error(f"Error getting workflow status: {e}")
            return {
                "status": "error",
                "error": str(e),
                "last_updated": self._get_timestamp()
            }
    
    def reset_workflow(self):
        """Reset workflow state"""
        try:
            # Simplified reset
            logger.info("Workflow reset successfully")
        except Exception as e:
            logger.error(f"Error resetting workflow: {e}")

# Global workflow instance will be created with API key
def create_workflow(anthropic_api_key: str) -> CampaignAnalysisWorkflow:
    """Create workflow instance with API key"""
    return CampaignAnalysisWorkflow(anthropic_api_key)
