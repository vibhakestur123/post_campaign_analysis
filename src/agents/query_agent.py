"""
Query Agent - Converts natural language to SQL queries
"""

import logging
from typing import Dict, Any, List, Optional
from langchain_anthropic import ChatAnthropic
from langchain.prompts import ChatPromptTemplate
from langchain.schema import HumanMessage, SystemMessage
import os
from dotenv import load_dotenv

load_dotenv()

logger = logging.getLogger(__name__)

class QueryAgent:
    """Agent for converting natural language to SQL queries"""
    
    def __init__(self):
        self.llm = ChatAnthropic(
            model="claude-3-5-sonnet-20241022",
            api_key=os.getenv("ANTHROPIC_API_KEY"),
            temperature=0.1
        )
        
        # Database schema information
        self.schema_info = self._get_schema_info()
        
        # Query templates
        self.query_templates = self._get_query_templates()
    
    def _get_schema_info(self) -> str:
        """Get database schema information"""
        return """
        Database Schema:
        
        Tables:
        1. delivery (campaign.gold.delivery)
           - Campaign Name (string)
           - Campaign Start Date (date)
           - Campaign End Date (date)
           - Advertiser Name (string)
           - Agency Name (string)
           - Placement ID (string)
           - Placement Name (string)
           - Ad Unit Position (string)
           - Series Name (string)
           - Show Name (string)
           - Video Vertical (string)
           - Device (string)
           - Property (string)
           - Creative ID (string)
           - Creative Name (string)
           - Creative Duration (string)
           - Format (string)
           - Sales Channel Type (string)
           - Delivered Impressions (number)
           - Delivered Revenue (number)
        
        2. pacing (campaign.gold.pacing)
           - Sales Order Name (string)
           - Sales Order ID (string)
           - Advertiser Name (string)
           - Agency Name (string)
           - Campaign Name (string)
           - Sales Order Start Date (string)
           - Order End Date (string)
           - CPM (number)
           - Guaranteed Imps (number)
           - Guaranteed Revenue (number)
           - Billable Impressions (Lifetime) (number)
           - Billable Revenue (Lifetime) (number)
           - 3P Imps (number)
        
        3. target_demo (campaign.gold.target_demo)
           - campaign_id (string)
           - campaign_name (string)
           - placement_id (string)
           - placement_name (string)
           - placement_start_date (date)
           - placement_end_date (date)
           - demo_band (string)
           - on_target_net_delivered_impressions (number)
        """
    
    def _get_query_templates(self) -> Dict[str, str]:
        """Get common query templates"""
        return {
            "show_campaigns": """
            SELECT 
                `Campaign Name`,
                `Advertiser Name`,
                `Agency Name`,
                `Campaign Start Date`,
                `Campaign End Date`,
                `Delivered Impressions`,
                `Delivered Revenue`
            FROM campaign.gold.delivery
            ORDER BY `Delivered Revenue` DESC
            LIMIT {limit}
            """,
            
            "top_campaigns": """
            SELECT 
                `Campaign Name`,
                `Advertiser Name`,
                `Agency Name`,
                `Delivered Impressions`,
                `Delivered Revenue`,
                CASE 
                    WHEN `Delivered Impressions` > 0 
                    THEN `Delivered Revenue` / `Delivered Impressions` * 1000 
                    ELSE 0 
                END as CPM
            FROM campaign.gold.delivery
            WHERE `Delivered Impressions` > 0
            ORDER BY {metric} DESC
            LIMIT {limit}
            """,
            
            "device_performance": """
            SELECT 
                Device,
                COUNT(*) as Campaign_Count,
                SUM(`Delivered Impressions`) as Total_Impressions,
                SUM(`Delivered Revenue`) as Total_Revenue,
                AVG(CASE 
                    WHEN `Delivered Impressions` > 0 
                    THEN `Delivered Revenue` / `Delivered Impressions` * 1000 
                    ELSE 0 
                END) as Avg_CPM
            FROM campaign.gold.delivery
            GROUP BY Device
            ORDER BY Total_Revenue DESC
            """,
            
            "demographic_analysis": """
            SELECT 
                td.demo_band,
                COUNT(*) as Campaign_Count,
                SUM(td.on_target_net_delivered_impressions) as Total_On_Target_Impressions,
                SUM(d.`Delivered Impressions`) as Total_Impressions,
                SUM(d.`Delivered Revenue`) as Total_Revenue
            FROM campaign.gold.target_demo td
            JOIN campaign.gold.delivery d ON td.campaign_name = d.`Campaign Name`
            GROUP BY td.demo_band
            ORDER BY Total_Revenue DESC
            """
        }
    
    def generate_sql_query(self, user_input: str, context: Optional[str] = None) -> Dict[str, Any]:
        """Generate SQL query from natural language input"""
        try:
            # Prepare the prompt
            system_prompt = f"""
            You are a SQL query expert for campaign analysis. Convert natural language queries to SQL.
            
            {self.schema_info}
            
            Rules:
            1. Always use proper table names with catalog.schema.table format
            2. Use backticks for column names with spaces
            3. Handle NULL values appropriately
            4. Use proper JOINs when needed
            5. Include ORDER BY clauses for better results
            6. Limit results to reasonable numbers (default 100, max 1000)
            7. Calculate CPM as (Revenue / Impressions) * 1000
            8. Use proper date formatting
            9. Handle division by zero in calculations
            
            Common query patterns:
            - "show campaigns" → List all campaigns with basic info
            - "top X campaigns" → Top campaigns by revenue/impressions
            - "device performance" → Performance by device type
            - "demographic analysis" → Performance by age groups
            - "campaign details for X" → Specific campaign information
            
            Return only the SQL query, no explanations.
            """
            
            user_prompt = f"""
            User Query: {user_input}
            
            Context: {context or "No previous context"}
            
            Generate the appropriate SQL query:
            """
            
            messages = [
                SystemMessage(content=system_prompt),
                HumanMessage(content=user_prompt)
            ]
            
            response = self.llm.invoke(messages)
            sql_query = response.content.strip()
            
            # Debug logging
            logger.info(f"Raw LLM response: {sql_query}")
            
            # Clean up the query
            sql_query = self._clean_sql_query(sql_query)
            logger.info(f"Cleaned query: {sql_query}")
            
            # Validate query structure
            validation_result = self._validate_query(sql_query)
            logger.info(f"Validation result: {validation_result}")
            
            return {
                "success": validation_result["valid"],
                "sql_query": sql_query,
                "query_type": self._classify_query_type(user_input),
                "parameters": self._extract_parameters(user_input),
                "validation": validation_result,
                "error": validation_result.get("error")
            }
            
        except Exception as e:
            logger.error(f"Error generating SQL query: {e}")
            return {
                "success": False,
                "sql_query": None,
                "query_type": "unknown",
                "parameters": {},
                "validation": {"valid": False, "error": str(e)},
                "error": str(e)
            }
    
    def _clean_sql_query(self, query: str) -> str:
        """Clean and format SQL query"""
        # Remove markdown formatting if present
        query = query.replace("```sql", "").replace("```", "")
        
        # Remove extra whitespace
        query = " ".join(query.split())
        
        # Ensure proper capitalization
        query = query.replace("select", "SELECT").replace("from", "FROM")
        query = query.replace("where", "WHERE").replace("order by", "ORDER BY")
        query = query.replace("group by", "GROUP BY").replace("limit", "LIMIT")
        
        # Enhance query to include campaign names for better identification
        query = self._enhance_with_campaign_names(query)
        
        return query.strip()
    
    def _enhance_with_campaign_names(self, query: str) -> str:
        """Add campaign names to queries for better identification"""
        query_lower = query.lower()
        
        logger.info(f"Original query: {query}")
        
        # Only enhance queries that use campaign tables
        if "campaign.gold.delivery" in query_lower or "campaign.gold.pacing" in query_lower:
            
            # For GROUP BY queries, check if we're grouping by something other than campaign name
            if "group by" in query_lower:
                # Check what's being grouped by
                group_by_start = query_lower.find("group by")
                group_by_clause = query_lower[group_by_start:query_lower.find("order by", group_by_start) if "order by" in query_lower[group_by_start:] else len(query_lower)]
                
                logger.info(f"Group BY clause: {group_by_clause}")
                
                # If grouping by device, advertiser, format, vertical, etc. (but NOT campaign name)
                if any(term in group_by_clause for term in ["device", "advertiser", "format", "vertical"]) and "campaign name" not in group_by_clause:
                    
                    # Check if campaign name is already in SELECT (not just COUNT(DISTINCT))
                    select_start = query_lower.find("select")
                    select_clause = query_lower[select_start:query_lower.find("from", select_start)]
                    
                    logger.info(f"SELECT clause: {select_clause}")
                    
                    # If campaign name is not directly selected (only COUNT(DISTINCT) or not at all)
                    if "`campaign name`" not in select_clause and "campaign_name" not in select_clause:
                        logger.info("Adding Campaign Name to SELECT and GROUP BY")
                        # Add campaign name to SELECT
                        query = query.replace("SELECT", "SELECT `Campaign Name`,", 1)
                        # Add campaign name to GROUP BY
                        query = query.replace("GROUP BY", "GROUP BY `Campaign Name`,", 1)
                
                # Special case: If grouping by advertiser, show individual campaigns
                elif "advertiser" in group_by_clause and "campaign name" not in group_by_clause:
                    logger.info("Adding Campaign Name for advertiser grouping")
                    # Add campaign name to SELECT
                    query = query.replace("SELECT", "SELECT `Campaign Name`,", 1)
                    # Add campaign name to GROUP BY
                    query = query.replace("GROUP BY", "GROUP BY `Campaign Name`,", 1)
            
            # For non-GROUP BY queries, just add campaign name to SELECT if not already there
            elif "select" in query_lower and "group by" not in query_lower:
                select_clause = query_lower[query_lower.find("select"):query_lower.find("from")]
                if "`campaign name`" not in select_clause and "campaign_name" not in select_clause:
                    logger.info("Adding Campaign Name to non-GROUP BY query")
                    query = query.replace("SELECT", "SELECT `Campaign Name`,", 1)
        
        logger.info(f"Enhanced query: {query}")
        return query
    
    def _validate_query(self, query: str) -> Dict[str, Any]:
        """Validate SQL query structure"""
        try:
            # Basic validation checks
            query_lower = query.lower()
            
            # Check for required keywords
            if "select" not in query_lower:
                return {"valid": False, "error": "Query must contain SELECT statement"}
            
            if "from" not in query_lower:
                return {"valid": False, "error": "Query must contain FROM clause"}
            
            # Check for dangerous operations
            dangerous_keywords = ["drop", "delete", "insert", "update", "alter", "create"]
            for keyword in dangerous_keywords:
                if keyword in query_lower:
                    return {"valid": False, "error": f"Dangerous operation detected: {keyword}"}
            
            # Check for proper table references (more flexible)
            if "campaign.gold" not in query and "delivery" not in query_lower and "pacing" not in query_lower and "target_demo" not in query_lower:
                return {"valid": False, "error": "Query must reference campaign tables"}
            
            return {"valid": True, "error": None}
            
        except Exception as e:
            return {"valid": False, "error": f"Validation error: {str(e)}"}
    
    def _classify_query_type(self, user_input: str) -> str:
        """Classify the type of query"""
        input_lower = user_input.lower()
        
        if "show" in input_lower and "campaign" in input_lower:
            return "show_campaigns"
        elif "top" in input_lower and "campaign" in input_lower:
            return "top_campaigns"
        elif "device" in input_lower:
            return "device_performance"
        elif "demographic" in input_lower or "age" in input_lower:
            return "demographic_analysis"
        elif "search" in input_lower:
            return "search_campaigns"
        elif "details" in input_lower or "specific" in input_lower:
            return "campaign_details"
        else:
            return "custom_query"
    
    def _extract_parameters(self, user_input: str) -> Dict[str, Any]:
        """Extract parameters from user input"""
        import re
        
        parameters = {}
        
        # Extract numbers
        numbers = re.findall(r'\d+', user_input)
        if numbers:
            parameters["limit"] = int(numbers[0])
        
        # Extract metrics
        if "revenue" in user_input.lower():
            parameters["metric"] = "revenue"
        elif "impression" in user_input.lower():
            parameters["metric"] = "impressions"
        elif "cpm" in user_input.lower():
            parameters["metric"] = "cpm"
        
        # Extract search terms
        if "for" in user_input.lower():
            parts = user_input.lower().split("for")
            if len(parts) > 1:
                parameters["search_term"] = parts[1].strip()
        
        return parameters
    
    def get_query_suggestions(self, query_type: str) -> List[str]:
        """Get query suggestions based on type"""
        suggestions = {
            "show_campaigns": [
                "Show all campaigns",
                "Show campaigns with revenue > $100,000",
                "Show campaigns by advertiser X"
            ],
            "top_campaigns": [
                "Top 5 campaigns by revenue",
                "Top 10 campaigns by impressions",
                "Top campaigns by CPM"
            ],
            "device_performance": [
                "Show device performance",
                "Compare mobile vs desktop performance",
                "Device performance by revenue"
            ],
            "demographic_analysis": [
                "Show demographic performance",
                "Age group performance analysis",
                "On-target delivery by demographics"
            ]
        }
        
        return suggestions.get(query_type, [])

# Global query agent instance
query_agent = QueryAgent()

