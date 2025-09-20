"""
Chart Templates
Handles chart type conversions and configurations
"""

import logging
import pandas as pd
from typing import Dict, Any, List, Optional
import re

logger = logging.getLogger(__name__)

class ChartConverter:
    """Converts between different chart types and configurations"""
    
    def __init__(self):
        self.chart_types = {
            "bar": "bar_chart",
            "bar_chart": "bar_chart",
            "pie": "pie_chart", 
            "pie_chart": "pie_chart",
            "line": "line_chart",
            "line_chart": "line_chart",
            "scatter": "scatter_plot",
            "scatter_plot": "scatter_plot",
            "area": "area_chart",
            "area_chart": "area_chart"
        }
        
        self.chart_templates = self._load_chart_templates()
    
    def _load_chart_templates(self) -> Dict[str, Dict[str, Any]]:
        """Load chart configuration templates"""
        return {
            "bar_chart": {
                "type": "bar_chart",
                "title": "Bar Chart",
                "x_axis": "category",
                "y_axis": "value",
                "orientation": "vertical",
                "color_scheme": "default"
            },
            "pie_chart": {
                "type": "pie_chart",
                "title": "Pie Chart",
                "value_field": "value",
                "label_field": "label",
                "color_scheme": "default"
            },
            "line_chart": {
                "type": "line_chart",
                "title": "Line Chart",
                "x_axis": "date",
                "y_axis": "value",
                "smooth": True,
                "color_scheme": "default"
            },
            "scatter_plot": {
                "type": "scatter_plot",
                "title": "Scatter Plot",
                "x_axis": "x_value",
                "y_axis": "y_value",
                "color_field": "category",
                "size_field": "size"
            },
            "area_chart": {
                "type": "area_chart",
                "title": "Area Chart",
                "x_axis": "date",
                "y_axis": "value",
                "stacked": False,
                "color_scheme": "default"
            }
        }
    
    def convert_chart(self, dataframe: pd.DataFrame, user_input: str) -> Dict[str, Any]:
        """Convert chart type based on user input"""
        try:
            if dataframe is None or dataframe.empty:
                return self._generate_empty_chart_config()
            
            # Extract target chart type from user input
            target_type = self._extract_chart_type(user_input)
            
            # Get current chart type (if any)
            current_type = self._detect_current_chart_type(dataframe)
            
            # Generate new chart configuration
            chart_config = self._generate_chart_config(dataframe, target_type, user_input)
            
            # Add conversion metadata
            chart_config["conversion_metadata"] = {
                "from_type": current_type,
                "to_type": target_type,
                "user_input": user_input,
                "data_shape": dataframe.shape
            }
            
            logger.info(f"Chart converted from {current_type} to {target_type}")
            return chart_config
            
        except Exception as e:
            logger.error(f"Error converting chart: {e}")
            return self._generate_error_chart_config(str(e))
    
    def _extract_chart_type(self, user_input: str) -> str:
        """Extract target chart type from user input"""
        try:
            input_lower = user_input.lower()
            
            # Look for chart type keywords
            for chart_type, normalized_type in self.chart_types.items():
                if chart_type in input_lower:
                    return normalized_type
            
            # Default to bar chart if no specific type mentioned
            return "bar_chart"
            
        except Exception as e:
            logger.error(f"Error extracting chart type: {e}")
            return "bar_chart"
    
    def _detect_current_chart_type(self, dataframe: pd.DataFrame) -> str:
        """Detect current chart type from dataframe structure"""
        try:
            # Simple heuristics to detect chart type
            if len(dataframe.columns) == 2:
                # Two columns - likely bar or pie chart
                if dataframe.iloc[:, 1].dtype in ['int64', 'float64']:
                    return "bar_chart"
                else:
                    return "pie_chart"
            elif len(dataframe.columns) >= 3:
                # Multiple columns - likely line or scatter plot
                return "line_chart"
            else:
                return "unknown"
                
        except Exception as e:
            logger.error(f"Error detecting chart type: {e}")
            return "unknown"
    
    def _generate_chart_config(self, dataframe: pd.DataFrame, chart_type: str, user_input: str) -> Dict[str, Any]:
        """Generate chart configuration for given type"""
        try:
            # Get base template
            config = self.chart_templates.get(chart_type, self.chart_templates["bar_chart"]).copy()
            
            # Customize based on data
            if chart_type == "bar_chart":
                config = self._configure_bar_chart(config, dataframe)
            elif chart_type == "pie_chart":
                config = self._configure_pie_chart(config, dataframe)
            elif chart_type == "line_chart":
                config = self._configure_line_chart(config, dataframe)
            elif chart_type == "scatter_plot":
                config = self._configure_scatter_plot(config, dataframe)
            elif chart_type == "area_chart":
                config = self._configure_area_chart(config, dataframe)
            
            # Add data
            config["data"] = self._prepare_chart_data(dataframe, chart_type)
            
            # Customize title based on user input
            config["title"] = self._generate_chart_title(user_input, chart_type)
            
            return config
            
        except Exception as e:
            logger.error(f"Error generating chart config: {e}")
            return self._generate_error_chart_config(str(e))
    
    def _configure_bar_chart(self, config: Dict[str, Any], dataframe: pd.DataFrame) -> Dict[str, Any]:
        """Configure bar chart specific settings"""
        try:
            # Set axis fields
            if len(dataframe.columns) >= 2:
                config["x_axis"] = dataframe.columns[0]
                config["y_axis"] = dataframe.columns[1]
            
            # Set orientation based on data
            if len(dataframe) > 10:
                config["orientation"] = "horizontal"  # Better for many categories
            else:
                config["orientation"] = "vertical"
            
            return config
            
        except Exception as e:
            logger.error(f"Error configuring bar chart: {e}")
            return config
    
    def _configure_pie_chart(self, config: Dict[str, Any], dataframe: pd.DataFrame) -> Dict[str, Any]:
        """Configure pie chart specific settings"""
        try:
            if len(dataframe.columns) >= 2:
                config["label_field"] = dataframe.columns[0]
                config["value_field"] = dataframe.columns[1]
            
            # Limit to top 10 categories for readability
            if len(dataframe) > 10:
                config["max_categories"] = 10
                config["others_label"] = "Others"
            
            return config
            
        except Exception as e:
            logger.error(f"Error configuring pie chart: {e}")
            return config
    
    def _configure_line_chart(self, config: Dict[str, Any], dataframe: pd.DataFrame) -> Dict[str, Any]:
        """Configure line chart specific settings"""
        try:
            if len(dataframe.columns) >= 2:
                config["x_axis"] = dataframe.columns[0]
                config["y_axis"] = dataframe.columns[1]
            
            # Check if x-axis looks like dates
            if dataframe.columns[0].lower() in ['date', 'time', 'timestamp']:
                config["x_axis_type"] = "date"
            else:
                config["x_axis_type"] = "category"
            
            return config
            
        except Exception as e:
            logger.error(f"Error configuring line chart: {e}")
            return config
    
    def _configure_scatter_plot(self, config: Dict[str, Any], dataframe: pd.DataFrame) -> Dict[str, Any]:
        """Configure scatter plot specific settings"""
        try:
            if len(dataframe.columns) >= 2:
                config["x_axis"] = dataframe.columns[0]
                config["y_axis"] = dataframe.columns[1]
            
            if len(dataframe.columns) >= 3:
                config["color_field"] = dataframe.columns[2]
            
            return config
            
        except Exception as e:
            logger.error(f"Error configuring scatter plot: {e}")
            return config
    
    def _configure_area_chart(self, config: Dict[str, Any], dataframe: pd.DataFrame) -> Dict[str, Any]:
        """Configure area chart specific settings"""
        try:
            if len(dataframe.columns) >= 2:
                config["x_axis"] = dataframe.columns[0]
                config["y_axis"] = dataframe.columns[1]
            
            # Check if data should be stacked
            if len(dataframe.columns) > 2:
                config["stacked"] = True
            
            return config
            
        except Exception as e:
            logger.error(f"Error configuring area chart: {e}")
            return config
    
    def _prepare_chart_data(self, dataframe: pd.DataFrame, chart_type: str) -> List[Dict[str, Any]]:
        """Prepare data for chart rendering"""
        try:
            if chart_type == "pie_chart":
                # Pie chart data format
                data = []
                for _, row in dataframe.iterrows():
                    data.append({
                        "label": str(row.iloc[0]),
                        "value": float(row.iloc[1]) if pd.notna(row.iloc[1]) else 0
                    })
                return data
            
            elif chart_type == "line_chart":
                # Line chart data format
                data = []
                for _, row in dataframe.iterrows():
                    data.append({
                        "x": str(row.iloc[0]),
                        "y": float(row.iloc[1]) if pd.notna(row.iloc[1]) else 0
                    })
                return data
            
            else:  # bar_chart, scatter_plot, area_chart
                # Generic data format
                data = []
                for _, row in dataframe.iterrows():
                    item = {}
                    for i, col in enumerate(dataframe.columns):
                        item[col] = row.iloc[i]
                    data.append(item)
                return data
                
        except Exception as e:
            logger.error(f"Error preparing chart data: {e}")
            return []
    
    def _generate_chart_title(self, user_input: str, chart_type: str) -> str:
        """Generate appropriate chart title"""
        try:
            # Extract key terms from user input
            input_lower = user_input.lower()
            
            # Look for performance indicators
            if "revenue" in input_lower:
                return f"Revenue Analysis - {chart_type.replace('_', ' ').title()}"
            elif "impression" in input_lower:
                return f"Impressions Analysis - {chart_type.replace('_', ' ').title()}"
            elif "device" in input_lower:
                return f"Device Performance - {chart_type.replace('_', ' ').title()}"
            elif "campaign" in input_lower:
                return f"Campaign Performance - {chart_type.replace('_', ' ').title()}"
            else:
                return f"Data Visualization - {chart_type.replace('_', ' ').title()}"
                
        except Exception as e:
            logger.error(f"Error generating chart title: {e}")
            return f"{chart_type.replace('_', ' ').title()}"
    
    def _generate_empty_chart_config(self) -> Dict[str, Any]:
        """Generate empty chart configuration"""
        return {
            "type": "bar_chart",
            "title": "No Data Available",
            "data": [],
            "error": "No data available for chart conversion"
        }
    
    def _generate_error_chart_config(self, error_message: str) -> Dict[str, Any]:
        """Generate error chart configuration"""
        return {
            "type": "bar_chart",
            "title": "Chart Conversion Error",
            "data": [],
            "error": error_message
        }
    
    def get_available_chart_types(self) -> List[str]:
        """Get list of available chart types"""
        return list(self.chart_types.keys())
    
    def get_chart_suggestions(self, dataframe: pd.DataFrame) -> List[str]:
        """Get chart type suggestions based on data"""
        try:
            suggestions = []
            
            if dataframe is None or dataframe.empty:
                return ["No data available for suggestions"]
            
            # Analyze data structure
            num_cols = len(dataframe.columns)
            num_rows = len(dataframe)
            
            if num_cols == 2:
                suggestions.extend(["bar_chart", "pie_chart"])
                if num_rows > 20:
                    suggestions.append("line_chart")
            elif num_cols >= 3:
                suggestions.extend(["line_chart", "scatter_plot"])
                if num_rows < 50:
                    suggestions.append("area_chart")
            
            return suggestions[:3]  # Return top 3 suggestions
            
        except Exception as e:
            logger.error(f"Error getting chart suggestions: {e}")
            return ["bar_chart", "pie_chart", "line_chart"]

# Global chart converter instance
chart_converter = ChartConverter()

