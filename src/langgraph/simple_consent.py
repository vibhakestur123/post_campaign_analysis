"""
Simplified Consent System
Handles data access permissions without LangGraph dependency
"""

from typing import Dict, List, Any, Optional
from langchain_anthropic import ChatAnthropic
import json
import logging

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class SimpleConsentWorkflow:
    """Simplified consent workflow for data access"""
    
    def __init__(self, anthropic_api_key: str):
        self.llm = ChatAnthropic(
            api_key=anthropic_api_key,
            model="claude-3-5-sonnet-20241022"
        )
    
    def analyze_query_sensitivity(self, query_sql: str) -> Dict[str, Any]:
        """Analyze query to determine data sensitivity"""
        try:
            analysis_prompt = f"""
            Analyze this database query and identify:
            1. Query intent (what the user wants to know)
            2. Required tables (which tables need to be accessed)
            3. Required columns (which specific columns are needed)
            4. Data sensitivity level (low, medium, high, critical)
            
            Query: {query_sql}
            
            Return JSON format:
            {{
                "intent": "string",
                "tables": ["table1", "table2"],
                "columns": ["column1", "column2"],
                "sensitivity": "low|medium|high|critical"
            }}
            """
            
            response = self.llm.invoke([{"role": "user", "content": analysis_prompt}])
            
            # Try to extract JSON from response
            content = response.content
            if "```json" in content:
                content = content.split("```json")[1].split("```")[0]
            elif "```" in content:
                content = content.split("```")[1].split("```")[0]
            
            # Clean up the content
            content = content.strip()
            
            # Try to find JSON object
            if content.startswith('{') and content.endswith('}'):
                analysis = json.loads(content)
            else:
                # Extract JSON from text
                import re
                json_match = re.search(r'\{.*\}', content, re.DOTALL)
                if json_match:
                    analysis = json.loads(json_match.group())
                else:
                    # Fallback to default values
                    analysis = {
                        "intent": "Data query",
                        "tables": ["delivery"],
                        "columns": ["campaign_name"],
                        "sensitivity": "medium"
                    }
            
            return {
                "query_intent": analysis.get("intent", ""),
                "required_tables": analysis.get("tables", []),
                "required_columns": analysis.get("columns", []),
                "data_sensitivity": analysis.get("sensitivity", "medium")
            }
            
        except Exception as e:
            logger.error(f"Error analyzing query sensitivity: {e}")
            return {
                "query_intent": "Unknown",
                "required_tables": [],
                "required_columns": [],
                "data_sensitivity": "medium"
            }
    
    def determine_consent_requirement(self, sensitivity: str) -> Dict[str, Any]:
        """Determine if consent is required based on sensitivity"""
        sensitivity_rules = {
            "low": {
                "description": "Basic campaign metrics (impressions, clicks)",
                "consent_required": True,
                "auto_approve": False
            },
            "medium": {
                "description": "Campaign performance data (revenue, CPM, delivery rates)",
                "consent_required": True,
                "auto_approve": False
            },
            "high": {
                "description": "Financial data (revenue, spend, profit margins)",
                "consent_required": True,
                "auto_approve": False
            },
            "critical": {
                "description": "Sensitive business data (customer PII, internal metrics)",
                "consent_required": True,
                "auto_approve": False
            }
        }
        
        rule = sensitivity_rules.get(sensitivity, sensitivity_rules["medium"])
        
        return {
            "consent_required": rule["consent_required"],
            "auto_approve": rule["auto_approve"],
            "description": rule["description"]
        }
    
    def generate_consent_request(self, analysis: Dict[str, Any]) -> str:
        """Generate consent request message"""
        try:
            consent_message = f"""
            🔒 **Data Access Consent Required**
            
            **Query Intent**: {analysis['query_intent']}
            **Data Sensitivity**: {analysis['data_sensitivity'].upper()}
            **Tables to Access**: {', '.join(analysis['required_tables'])}
            **Columns Required**: {', '.join(analysis['required_columns'])}
            
            **What this means**:
            - You're requesting access to {analysis['data_sensitivity']} sensitivity data
            - This includes information from {len(analysis['required_tables'])} table(s)
            - The query will analyze {len(analysis['required_columns'])} specific data points
            
            **Your options**:
            - ✅ **Approve**: Allow full access to execute this query
            - ❌ **Deny**: Block access to this data
            - 🔧 **Modify**: Suggest alternative query with lower sensitivity
            - ⏹️ **Cancel**: Stop this request entirely
            
            Please respond with: APPROVE, DENY, MODIFY, or CANCEL
            """
            
            return consent_message
            
        except Exception as e:
            logger.error(f"Error generating consent request: {e}")
            return "Error generating consent request"
    
    def process_consent_response(self, user_response: str) -> Dict[str, Any]:
        """Process user's consent response"""
        try:
            user_response = user_response.upper().strip()
            
            if user_response == "APPROVE":
                return {
                    "consent_status": "approved",
                    "execution_allowed": True,
                    "consent_reason": "User approved data access"
                }
            elif user_response == "DENY":
                return {
                    "consent_status": "denied",
                    "execution_allowed": False,
                    "consent_reason": "User denied data access"
                }
            elif user_response == "CANCEL":
                return {
                    "consent_status": "cancelled",
                    "execution_allowed": False,
                    "consent_reason": "User cancelled request"
                }
            elif user_response == "MODIFY":
                return {
                    "consent_status": "modify",
                    "execution_allowed": False,
                    "consent_reason": "User requested query modification"
                }
            else:
                return {
                    "consent_status": "denied",
                    "execution_allowed": False,
                    "consent_reason": f"Invalid response: {user_response}"
                }
                
        except Exception as e:
            logger.error(f"Error processing consent response: {e}")
            return {
                "consent_status": "error",
                "execution_allowed": False,
                "consent_reason": f"Error processing consent: {e}"
            }
    
    def generate_alternative_queries(self, original_query: str, analysis: Dict[str, Any]) -> List[str]:
        """Generate alternative query suggestions"""
        try:
            alternatives_prompt = f"""
            The user requested to modify this query due to data sensitivity concerns:
            
            Original Query: {original_query}
            Sensitivity Level: {analysis['data_sensitivity']}
            Required Tables: {analysis['required_tables']}
            Required Columns: {analysis['required_columns']}
            
            Suggest 2-3 alternative queries that:
            1. Provide similar insights with lower data sensitivity
            2. Use fewer sensitive columns
            3. Focus on aggregated metrics instead of detailed data
            
            Return as JSON array of alternative queries:
            [
                {{
                    "description": "Alternative 1 description",
                    "sql": "SELECT ... FROM ...",
                    "sensitivity": "low|medium",
                    "benefits": "What insights this provides"
                }}
            ]
            """
            
            response = self.llm.invoke([{"role": "user", "content": alternatives_prompt}])
            
            # Try to extract JSON from response
            content = response.content
            if "```json" in content:
                content = content.split("```json")[1].split("```")[0]
            elif "```" in content:
                content = content.split("```")[1].split("```")[0]
            
            # Clean up the content
            content = content.strip()
            
            # Try to find JSON array
            if content.startswith('[') and content.endswith(']'):
                alternatives = json.loads(content)
            else:
                # Extract JSON from text
                import re
                json_match = re.search(r'\[.*\]', content, re.DOTALL)
                if json_match:
                    alternatives = json.loads(json_match.group())
                else:
                    # Fallback to default alternatives
                    alternatives = [
                        {
                            "description": "Basic campaign list",
                            "sql": "SELECT campaign_name FROM delivery LIMIT 5",
                            "sensitivity": "low",
                            "benefits": "Shows only campaign names without sensitive data"
                        }
                    ]
            
            return [
                f"**{alt['description']}**\n"
                f"SQL: `{alt['sql']}`\n"
                f"Sensitivity: {alt['sensitivity']}\n"
                f"Benefits: {alt['benefits']}"
                for alt in alternatives
            ]
            
        except Exception as e:
            logger.error(f"Error generating alternatives: {e}")
            return [
                "Error generating alternatives",
                "Please try rephrasing your query"
            ]
    
    def process_consent_request(self, query_sql: str, user_response: str = "") -> Dict[str, Any]:
        """Process a complete consent request"""
        try:
            # Step 1: Analyze query sensitivity
            analysis = self.analyze_query_sensitivity(query_sql)
            
            # Step 2: Determine consent requirement
            consent_rule = self.determine_consent_requirement(analysis['data_sensitivity'])
            
            # Step 3: If auto-approve, return approved
            if consent_rule['auto_approve']:
                return {
                    "consent_status": "approved",
                    "execution_allowed": True,
                    "consent_reason": f"Auto-approved: {consent_rule['description']}",
                    "data_sensitivity": analysis['data_sensitivity'],
                    "required_tables": analysis['required_tables'],
                    "required_columns": analysis['required_columns'],
                    "alternative_suggestions": [],
                    "query_intent": analysis['query_intent']
                }
            
            # Step 4: If no user response yet, return pending
            if not user_response:
                return {
                    "consent_status": "pending",
                    "execution_allowed": False,
                    "consent_reason": self.generate_consent_request(analysis),
                    "data_sensitivity": analysis['data_sensitivity'],
                    "required_tables": analysis['required_tables'],
                    "required_columns": analysis['required_columns'],
                    "alternative_suggestions": [],
                    "query_intent": analysis['query_intent']
                }
            
            # Step 5: Process user response
            consent_result = self.process_consent_response(user_response)
            
            # Step 6: Add analysis data to result
            consent_result.update({
                "data_sensitivity": analysis['data_sensitivity'],
                "required_tables": analysis['required_tables'],
                "required_columns": analysis['required_columns'],
                "query_intent": analysis['query_intent']
            })
            
            # Step 7: Generate alternatives if requested
            if consent_result['consent_status'] == 'modify':
                consent_result['alternative_suggestions'] = self.generate_alternative_queries(query_sql, analysis)
            else:
                consent_result['alternative_suggestions'] = []
            
            return consent_result
            
        except Exception as e:
            logger.error(f"Error processing consent request: {e}")
            return {
                "consent_status": "error",
                "execution_allowed": False,
                "consent_reason": f"Error processing consent: {e}",
                "data_sensitivity": "unknown",
                "required_tables": [],
                "required_columns": [],
                "alternative_suggestions": [],
                "query_intent": ""
            }
