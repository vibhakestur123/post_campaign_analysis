"""
Component Selector
Maps query analysis to relevant visualization components
"""

import logging
from typing import List, Dict, Set
from .query_analyzer import QueryAnalysis

logger = logging.getLogger(__name__)

class ComponentSelector:
    """Selects relevant components based on query analysis"""
    
    def __init__(self):
        # Core components that are always shown
        self.core_components = [
            "exec_summary",
            "kpi_summary_card"
        ]
        
        # Component mapping based on metrics
        self.metric_components = {
            "impressions": [
                "performance_bar_chart",
                "daily_delivery_line_chart",
                "device_performance_comparison"
            ],
            "revenue": [
                "device_spend_pie",
                "campaign_performance_table",
                "content_block_1"
            ],
            "ctr": [
                "performance_bar_chart",
                "content_block_2"
            ],
            "cpm": [
                "performance_bar_chart",
                "campaign_parameters"
            ],
            "conversion": [
                "performance_bar_chart",
                "content_block_1"
            ],
            "spend": [
                "device_spend_pie",
                "campaign_performance_table"
            ],
            "delivery": [
                "daily_delivery_line_chart",
                "pacing_analysis",
                "content_block_1"
            ],
            "demographics": [
                "demographic_breakdown_pie",
                "content_block_2"
            ],
            "device": [
                "device_spend_pie",
                "device_performance_comparison",
                "content_block_2"
            ],
            "campaign": [
                "campaign_performance_table",
                "campaign_parameters"
            ]
        }
        
        # Component mapping based on focus areas
        self.focus_components = {
            "mobile": [
                "device_performance_comparison",
                "device_spend_pie",
                "content_block_2"
            ],
            "desktop": [
                "device_performance_comparison",
                "device_spend_pie",
                "content_block_2"
            ],
            "tablet": [
                "device_performance_comparison",
                "device_spend_pie",
                "content_block_2"
            ],
            "ctv": [
                "device_performance_comparison",
                "device_spend_pie",
                "content_block_2"
            ],
            "top_performers": [
                "campaign_performance_table",
                "content_block_1"
            ],
            "worst_performers": [
                "campaign_performance_table",
                "content_block_1"
            ],
            "recent": [
                "daily_delivery_line_chart",
                "content_block_1"
            ],
            "historical": [
                "daily_delivery_line_chart",
                "content_block_1"
            ]
        }
        
        # Intent-based component mapping
        self.intent_components = {
            "comprehensive_analysis": "all",  # Special case - show all components
            "top_performers": [
                "campaign_performance_table",
                "performance_bar_chart",
                "content_block_1"
            ],
            "worst_performers": [
                "campaign_performance_table",
                "performance_bar_chart",
                "content_block_1"
            ],
            "comparison": [
                "device_performance_comparison",
                "demographic_breakdown_pie",
                "campaign_performance_table"
            ],
            "trend_analysis": [
                "daily_delivery_line_chart",
                "performance_bar_chart",
                "content_block_1"
            ],
            "specific_analysis": []  # Will be determined by metrics and focus areas
        }
        
        # All available components
        self.all_components = [
            "exec_summary",
            "content_block_1",
            "performance_bar_chart",
            "device_spend_pie",
            "content_block_2",
            "campaign_performance_table",
            "campaign_parameters",
            "kpi_summary_card",
            "daily_delivery_line_chart",
            "device_performance_comparison",
            "demographic_breakdown_pie",
            "pacing_analysis"
        ]
    
    def select_components(self, query_analysis: QueryAnalysis) -> List[str]:
        """Select relevant components based on query analysis"""
        try:
            selected_components = set()
            
            # Always add core components
            selected_components.update(self.core_components)
            
            # Handle comprehensive analysis (show all components) - only for truly generic queries
            if (query_analysis.intent == "comprehensive_analysis" and 
                query_analysis.specificity_level == "generic" and 
                not query_analysis.metrics and 
                not query_analysis.focus_areas):
                selected_components.update(self.all_components)
                logger.info("Selected all components for comprehensive analysis")
                return list(selected_components)
            
            # Add components based on metrics
            for metric in query_analysis.metrics:
                if metric in self.metric_components:
                    selected_components.update(self.metric_components[metric])
                    logger.info(f"Added components for metric: {metric}")
            
            # Add components based on focus areas
            for focus_area in query_analysis.focus_areas:
                if focus_area in self.focus_components:
                    selected_components.update(self.focus_components[focus_area])
                    logger.info(f"Added components for focus area: {focus_area}")
            
            # Add components based on intent
            if query_analysis.intent in self.intent_components:
                intent_components = self.intent_components[query_analysis.intent]
                if intent_components != "all" and intent_components:
                    selected_components.update(intent_components)
                    logger.info(f"Added components for intent: {query_analysis.intent}")
            
            # Ensure we have at least 4 components for specific queries
            if len(selected_components) < 4:
                # Add some default components
                default_components = [
                    "performance_bar_chart",
                    "campaign_performance_table",
                    "content_block_1"
                ]
                selected_components.update(default_components)
                logger.info("Added default components to meet minimum requirement")
            
            # Remove duplicates and return
            result = list(selected_components)
            logger.info(f"Selected {len(result)} components: {result}")
            return result
            
        except Exception as e:
            logger.error(f"Error selecting components: {e}")
            # Fallback to core components + some defaults
            return self.core_components + ["performance_bar_chart", "campaign_performance_table", "content_block_1"]
    
    def get_component_metadata(self, component_id: str) -> Dict:
        """Get metadata for a specific component"""
        metadata = {
            "exec_summary": {
                "type": "card",
                "title": "Executive Summary",
                "description": "Key performance metrics overview"
            },
            "kpi_summary_card": {
                "type": "card", 
                "title": "Key Performance Indicators",
                "description": "Detailed KPI metrics"
            },
            "performance_bar_chart": {
                "type": "bar_chart",
                "title": "Key Performance Metrics",
                "description": "Performance metrics comparison"
            },
            "device_spend_pie": {
                "type": "pie_chart",
                "title": "Spend Distribution by Device",
                "description": "Revenue breakdown by device type"
            },
            "device_performance_comparison": {
                "type": "bar_chart",
                "title": "Device Performance Comparison",
                "description": "Impressions by device type"
            },
            "demographic_breakdown_pie": {
                "type": "pie_chart",
                "title": "Target Demographics Distribution",
                "description": "Audience demographic breakdown"
            },
            "daily_delivery_line_chart": {
                "type": "line_chart",
                "title": "Daily Delivery Trend",
                "description": "Performance trends over time"
            },
            "campaign_performance_table": {
                "type": "table",
                "title": "Top Performing Campaigns",
                "description": "Campaign performance data"
            },
            "campaign_parameters": {
                "type": "key_value",
                "title": "Campaign Parameters",
                "description": "Campaign configuration details"
            },
            "pacing_analysis": {
                "type": "key_value",
                "title": "Pacing Analysis",
                "description": "Campaign delivery pacing metrics"
            },
            "content_block_1": {
                "type": "content",
                "title": "Campaign Insights",
                "description": "Performance analysis insights"
            },
            "content_block_2": {
                "type": "content",
                "title": "Performance Insights",
                "description": "Additional performance insights"
            }
        }
        
        return metadata.get(component_id, {
            "type": "unknown",
            "title": "Unknown Component",
            "description": "Component metadata not available"
        })

# Global component selector instance
component_selector = ComponentSelector()
