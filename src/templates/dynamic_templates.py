"""
Dynamic Template Generator
Generates custom report templates based on selected components
"""

import logging
import json
from typing import Dict, List, Any
from ..analysis.component_selector import component_selector

logger = logging.getLogger(__name__)

class DynamicTemplateGenerator:
    """Generates dynamic report templates based on selected components"""
    
    def __init__(self):
        self.component_selector = component_selector
        self.base_template = self._load_base_template()
    
    def _load_base_template(self) -> Dict[str, Any]:
        """Load the base template with all possible components"""
        return {
            "components": [
                {
                    "id": "exec_summary",
                    "type": "card",
                    "title": "Executive Summary",
                    "items": []
                },
                {
                    "id": "content_block_1",
                    "type": "content",
                    "title": "Campaign Insights",
                    "items": []
                },
                {
                    "id": "performance_bar_chart",
                    "type": "bar_chart",
                    "title": "Key Performance Metrics",
                    "value_type": "number",
                    "series": []
                },
                {
                    "id": "device_spend_pie",
                    "type": "pie_chart",
                    "title": "Spend Distribution by Device",
                    "value_type": "spend",
                    "series": []
                },
                {
                    "id": "content_block_2",
                    "type": "content",
                    "title": "Performance Insights",
                    "items": []
                },
                {
                    "id": "campaign_performance_table",
                    "type": "table",
                    "title": "Top Performing Campaigns",
                    "header": ["Campaign Name", "Impressions", "Revenue ($)", "CPM ($)"],
                    "rows": []
                },
                {
                    "id": "campaign_parameters",
                    "type": "key_value",
                    "title": "Campaign Parameters",
                    "items": []
                },
                {
                    "id": "kpi_summary_card",
                    "type": "card",
                    "title": "Key Performance Indicators",
                    "items": []
                },
                {
                    "id": "daily_delivery_line_chart",
                    "type": "line_chart",
                    "title": "Daily Delivery Trend",
                    "x_field": "date",
                    "series": []
                },
                {
                    "id": "device_performance_comparison",
                    "type": "bar_chart",
                    "title": "Device Performance Comparison",
                    "value_type": "impressions",
                    "series": []
                },
                {
                    "id": "demographic_breakdown_pie",
                    "type": "pie_chart",
                    "title": "Target Demographics Distribution",
                    "value_type": "impressions",
                    "series": []
                },
                {
                    "id": "pacing_analysis",
                    "type": "key_value",
                    "title": "Pacing Analysis",
                    "items": []
                }
            ]
        }
    
    def generate_template(self, selected_components: List[str]) -> Dict[str, Any]:
        """Generate a custom template with only selected components"""
        try:
            # Create a copy of the base template
            template = json.loads(json.dumps(self.base_template))
            
            # Filter components to only include selected ones
            filtered_components = []
            for component in template["components"]:
                if component["id"] in selected_components:
                    filtered_components.append(component)
            
            # Update template with filtered components
            template["components"] = filtered_components
            
            # Add metadata about the selection
            template["metadata"] = {
                "selected_components": selected_components,
                "total_components": len(filtered_components),
                "generated_dynamically": True
            }
            
            logger.info(f"Generated dynamic template with {len(filtered_components)} components")
            return template
            
        except Exception as e:
            logger.error(f"Error generating dynamic template: {e}")
            # Fallback to base template
            return self.base_template
    
    def get_component_template(self, component_id: str) -> Dict[str, Any]:
        """Get the template for a specific component"""
        for component in self.base_template["components"]:
            if component["id"] == component_id:
                return component
        return {}
    
    def validate_components(self, selected_components: List[str]) -> List[str]:
        """Validate and filter selected components"""
        valid_components = []
        all_component_ids = [comp["id"] for comp in self.base_template["components"]]
        
        for component_id in selected_components:
            if component_id in all_component_ids:
                valid_components.append(component_id)
            else:
                logger.warning(f"Invalid component ID: {component_id}")
        
        return valid_components
    
    def get_template_summary(self, template: Dict[str, Any]) -> Dict[str, Any]:
        """Get a summary of the generated template"""
        components = template.get("components", [])
        
        # Count component types
        type_counts = {}
        for component in components:
            comp_type = component.get("type", "unknown")
            type_counts[comp_type] = type_counts.get(comp_type, 0) + 1
        
        return {
            "total_components": len(components),
            "component_types": type_counts,
            "component_ids": [comp["id"] for comp in components],
            "is_dynamic": template.get("metadata", {}).get("generated_dynamically", False)
        }

# Global dynamic template generator instance
dynamic_template_generator = DynamicTemplateGenerator()
