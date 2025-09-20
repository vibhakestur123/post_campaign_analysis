"""
Query Analysis Engine
Analyzes user queries to extract key metrics, topics, and intent for dynamic component selection
"""

import logging
import re
from typing import Dict, List, Set
from dataclasses import dataclass

logger = logging.getLogger(__name__)

@dataclass
class QueryAnalysis:
    """Structured analysis of user query"""
    intent: str
    metrics: List[str]
    focus_areas: List[str]
    specificity_level: str  # "generic" or "specific"
    chart_types: List[str]
    table_types: List[str]

class QueryAnalyzer:
    """Analyzes user queries to determine relevant components"""
    
    def __init__(self):
        # Define metric keywords and their categories
        self.metric_keywords = {
            "impressions": ["impressions", "imp", "views", "reach"],
            "revenue": ["revenue", "revenue", "income", "earnings", "money"],
            "ctr": ["ctr", "click-through", "click through", "clicks"],
            "cpm": ["cpm", "cost per thousand", "cost per mille"],
            "conversion": ["conversion", "conversions", "converted"],
            "spend": ["spend", "spending", "cost", "budget"],
            "delivery": ["delivery", "delivered", "pacing"],
            "demographics": ["demographics", "demo", "age", "gender", "audience"],
            "device": ["device", "mobile", "desktop", "tablet", "ctv"],
            "campaign": ["campaign", "campaigns", "ad", "ads"]
        }
        
        # Define focus area keywords
        self.focus_keywords = {
            "mobile": ["mobile", "phone", "smartphone"],
            "desktop": ["desktop", "computer", "pc"],
            "tablet": ["tablet", "ipad"],
            "ctv": ["ctv", "connected tv", "tv", "television"],
            "top_performers": ["top", "best", "highest", "leading"],
            "worst_performers": ["worst", "lowest", "poor", "underperforming"],
            "recent": ["recent", "latest", "new", "current"],
            "historical": ["historical", "past", "previous", "old"]
        }
        
        # Define chart type preferences based on metrics
        self.metric_chart_preferences = {
            "impressions": ["bar_chart", "line_chart", "table"],
            "revenue": ["pie_chart", "bar_chart", "table"],
            "ctr": ["bar_chart", "line_chart", "table"],
            "cpm": ["bar_chart", "line_chart", "table"],
            "conversion": ["bar_chart", "table"],
            "spend": ["pie_chart", "bar_chart", "table"],
            "delivery": ["line_chart", "bar_chart", "table"],
            "demographics": ["pie_chart", "bar_chart", "table"],
            "device": ["pie_chart", "bar_chart", "table"],
            "campaign": ["table", "bar_chart"]
        }
        
        # Generic query patterns that should show all components
        self.generic_patterns = [
            r"show me my campaigns",
            r"generate.*report",
            r"campaign.*overview",
            r"dashboard",
            r"summary",
            r"analysis",
            r"all.*campaigns",
            r"comprehensive.*view"
        ]
    
    def analyze_query(self, user_input: str) -> QueryAnalysis:
        """Analyze user query and return structured analysis"""
        try:
            user_input_lower = user_input.lower()
            
            # Extract metrics
            metrics = self._extract_metrics(user_input_lower)
            
            # Extract focus areas
            focus_areas = self._extract_focus_areas(user_input_lower)
            
            # Determine intent
            intent = self._determine_intent(user_input_lower)
            
            # Determine specificity level
            specificity_level = self._determine_specificity(user_input_lower)
            
            # Determine chart types based on metrics
            chart_types = self._determine_chart_types(metrics)
            
            # Determine table types
            table_types = self._determine_table_types(metrics, focus_areas)
            
            return QueryAnalysis(
                intent=intent,
                metrics=metrics,
                focus_areas=focus_areas,
                specificity_level=specificity_level,
                chart_types=chart_types,
                table_types=table_types
            )
            
        except Exception as e:
            logger.error(f"Error analyzing query: {e}")
            # Return generic analysis as fallback
            return QueryAnalysis(
                intent="general",
                metrics=[],
                focus_areas=[],
                specificity_level="generic",
                chart_types=["bar_chart", "pie_chart", "line_chart"],
                table_types=["campaign_table"]
            )
    
    def _extract_metrics(self, user_input: str) -> List[str]:
        """Extract relevant metrics from user input"""
        metrics = []
        for metric, keywords in self.metric_keywords.items():
            if any(keyword in user_input for keyword in keywords):
                metrics.append(metric)
        return metrics
    
    def _extract_focus_areas(self, user_input: str) -> List[str]:
        """Extract focus areas from user input"""
        focus_areas = []
        for area, keywords in self.focus_keywords.items():
            if any(keyword in user_input for keyword in keywords):
                focus_areas.append(area)
        return focus_areas
    
    def _determine_intent(self, user_input: str) -> str:
        """Determine the intent of the query"""
        if any(re.search(pattern, user_input) for pattern in self.generic_patterns):
            return "comprehensive_analysis"
        elif "top" in user_input or "best" in user_input:
            return "top_performers"
        elif "worst" in user_input or "lowest" in user_input:
            return "worst_performers"
        elif "compare" in user_input:
            return "comparison"
        elif "trend" in user_input or "over time" in user_input:
            return "trend_analysis"
        else:
            return "specific_analysis"
    
    def _determine_specificity(self, user_input: str) -> str:
        """Determine if query is generic or specific"""
        # Check for generic patterns first
        if any(re.search(pattern, user_input) for pattern in self.generic_patterns):
            return "generic"
        
        # Check for specific metrics or focus areas
        metrics = self._extract_metrics(user_input)
        focus_areas = self._extract_focus_areas(user_input)
        
        # If no specific metrics or focus areas, it's generic
        if not metrics and not focus_areas:
            return "generic"
        
        # If it has specific metrics or focus areas, it's specific
        return "specific"
    
    def _determine_chart_types(self, metrics: List[str]) -> List[str]:
        """Determine preferred chart types based on metrics"""
        chart_types = set()
        
        for metric in metrics:
            if metric in self.metric_chart_preferences:
                chart_types.update(self.metric_chart_preferences[metric])
        
        # Default chart types if no specific metrics
        if not chart_types:
            chart_types = {"bar_chart", "pie_chart", "line_chart"}
        
        return list(chart_types)
    
    def _determine_table_types(self, metrics: List[str], focus_areas: List[str]) -> List[str]:
        """Determine preferred table types based on metrics and focus areas"""
        table_types = []
        
        if "campaign" in metrics or not metrics:
            table_types.append("campaign_table")
        
        if "device" in focus_areas:
            table_types.append("device_table")
        
        if "demographics" in focus_areas:
            table_types.append("demographic_table")
        
        return table_types

# Global analyzer instance
query_analyzer = QueryAnalyzer()
