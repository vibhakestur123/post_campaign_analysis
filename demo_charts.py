"""
Campaign Charts Demo
Demonstrates all 12 chart types for the Campaign Analytics System
"""

import streamlit as st
import pandas as pd
import sys
import os
from datetime import datetime

# Add src to path
sys.path.append(os.path.join(os.path.dirname(__file__), 'src'))

from src.templates.campaign_charts import campaign_charts

# Configure Streamlit page
st.set_page_config(
    page_title="📊 Campaign Analytics Charts Demo",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded"
)

def main():
    """Main demo application"""
    st.title("📊 Campaign Analytics Charts Demo")
    st.markdown("**All 12 Chart Types Available in Your Campaign Analytics System**")
    
    # Check Databricks connection
    try:
        from src.database.databricks_client import databricks_client
        
        if databricks_client is None:
            st.error("❌ Databricks client not available. Please check your configuration.")
            return
        
        if databricks_client.test_connection():
            st.success("✅ Connected to Databricks successfully")
        else:
            st.error("❌ Failed to connect to Databricks")
            return
            
    except Exception as e:
        st.error(f"❌ Error connecting to Databricks: {e}")
        return
    
    # Generate all charts from Databricks
    with st.spinner("🔄 Fetching data from Databricks and generating all 12 chart types..."):
        charts_result = campaign_charts.generate_all_charts_from_databricks()
    
    charts = charts_result.get("charts", {})
    metadata = charts_result.get("metadata", {})
    
    # Display metadata
    col1, col2, col3, col4 = st.columns(4)
    with col1:
        st.metric("Total Charts", metadata.get("total_charts", 0))
    with col2:
        st.metric("Data Rows", metadata.get("data_shape", (0, 0))[0])
    with col3:
        st.metric("Data Source", metadata.get("data_source", "Unknown"))
    with col4:
        st.metric("Generated", datetime.now().strftime("%H:%M:%S"))
    
    st.divider()
    
    # Display all charts
    if charts:
        # 1. Executive Summary Report (Card-based)
        exec_summary = charts.get("executive_summary")
        if exec_summary:
            st.header("📊 1. Executive Summary Report")
            st.markdown("*Type: Card-based summary | Content: Total revenue, impressions, campaign count, average CPM | Purpose: High-level overview for executives*")
            _render_card_component(exec_summary)
            st.divider()
        
        # 2. Campaign Performance Report (Table format)
        campaign_perf = charts.get("campaign_performance")
        if campaign_perf:
            st.header("📋 2. Campaign Performance Report")
            st.markdown("*Type: Table format | Content: Detailed campaign data with headers and rows | Purpose: Detailed performance analysis*")
            _render_table_component(campaign_perf)
            st.divider()
        
        # 3. Campaign Insights Content Block
        campaign_insights = charts.get("campaign_insights")
        if campaign_insights:
            st.header("📝 3. Campaign Insights Content Block")
            st.markdown("*Type: Content/text analysis | Content: AI-generated performance insights and analysis | Purpose: Narrative insights about campaign performance*")
            _render_content_component(campaign_insights)
            st.divider()
        
        # 4. Performance Bar Chart
        perf_bar = charts.get("performance_bar")
        if perf_bar:
            st.header("📊 4. Performance Bar Chart")
            st.markdown("*Type: Bar chart | Content: Top campaigns by revenue (top 8-10 campaigns) | Purpose: Visual comparison of campaign performance*")
            _render_bar_chart_component(perf_bar)
            st.divider()
        
        # 5. Device Performance Chart (Pie chart)
        device_perf = charts.get("device_performance")
        if device_perf:
            st.header("🥧 5. Device Performance Chart")
            st.markdown("*Type: Pie chart | Content: Impressions distribution by device type | Purpose: Device targeting effectiveness analysis*")
            _render_pie_chart_component(device_perf)
            st.divider()
        
        # 6. Performance Insights Block
        perf_insights = charts.get("performance_insights")
        if perf_insights:
            st.header("📝 6. Performance Insights Block")
            st.markdown("*Type: Content analysis | Content: Detailed performance analysis with metrics | Purpose: In-depth performance commentary*")
            _render_content_component(perf_insights)
            st.divider()
        
        # 7. Top Performing Campaigns Chart (Horizontal bar)
        top_campaigns = charts.get("top_campaigns")
        if top_campaigns:
            st.header("📊 7. Top Performing Campaigns Chart")
            st.markdown("*Type: Bar chart (horizontal) | Content: Top 10 campaigns by revenue | Purpose: Best performing campaigns visualization*")
            _render_bar_chart_component(top_campaigns)
            st.divider()
        
        # 8. Campaign Parameters Key-Value
        campaign_params = charts.get("campaign_parameters")
        if campaign_params:
            st.header("🔑 8. Campaign Parameters Key-Value")
            st.markdown("*Type: Key-value pairs | Content: Total campaigns, average CPM, total revenue, impressions | Purpose: Quick reference metrics*")
            _render_key_value_component(campaign_params)
            st.divider()
        
        # 9. Format Effectiveness Chart
        format_eff = charts.get("format_effectiveness")
        if format_eff:
            st.header("📊 9. Format Effectiveness Chart")
            st.markdown("*Type: Bar chart | Content: Revenue by ad format (top 8 formats) | Purpose: Format performance analysis*")
            _render_bar_chart_component(format_eff)
            st.divider()
        
        # 10. Advertiser Performance Chart
        advertiser_perf = charts.get("advertiser_performance")
        if advertiser_perf:
            st.header("📊 10. Advertiser Performance Chart")
            st.markdown("*Type: Bar chart | Content: Revenue comparison by advertiser (top 10) | Purpose: Advertiser performance comparison*")
            _render_bar_chart_component(advertiser_perf)
            st.divider()
        
        # 11. Demographic Analysis Chart
        demo_analysis = charts.get("demographic_analysis")
        if demo_analysis:
            st.header("📊 11. Demographic Analysis Chart")
            st.markdown("*Type: Bar chart | Content: On-target impressions by demographic band | Purpose: Demographic targeting effectiveness*")
            _render_bar_chart_component(demo_analysis)
            st.divider()
        
        # 12. Creative Performance Chart (Line chart)
        creative_perf = charts.get("creative_performance")
        if creative_perf:
            st.header("📈 12. Creative Performance Chart")
            st.markdown("*Type: Line chart | Content: Revenue trend by creative duration | Purpose: Creative performance analysis over time*")
            _render_line_chart_component(creative_perf)
            st.divider()
        
        # Summary
        st.header("🎉 All Charts Generated Successfully!")
        st.success(f"✅ Generated {len(charts)} chart types from your campaign data")
        
        # Show chart types summary
        with st.expander("📋 Chart Types Summary"):
            chart_types = [
                "1. Executive Summary Report (Card-based)",
                "2. Campaign Performance Report (Table format)", 
                "3. Campaign Insights Content Block",
                "4. Performance Bar Chart",
                "5. Device Performance Chart (Pie chart)",
                "6. Performance Insights Block",
                "7. Top Performing Campaigns Chart (Horizontal bar)",
                "8. Campaign Parameters Key-Value",
                "9. Format Effectiveness Chart",
                "10. Advertiser Performance Chart",
                "11. Demographic Analysis Chart",
                "12. Creative Performance Chart (Line chart)"
            ]
            
            for chart_type in chart_types:
                st.markdown(f"✅ {chart_type}")
    
    else:
        st.error("❌ No charts were generated. Please check your data.")

def _render_card_component(component):
    """Render card component with KPIs"""
    title = component.get("title", "KPI Card")
    items = component.get("items", [])
    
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

def _render_content_component(component):
    """Render content block with narrative insights"""
    title = component.get("title", "Insights")
    items = component.get("items", [])
    
    for item in items:
        item_title = item.get("title", "")
        message = item.get("message", "")
        
        if item_title:
            st.markdown(f"**{item_title}**")
        if message:
            st.markdown(message)

def _render_bar_chart_component(component):
    """Render bar chart component"""
    title = component.get("title", "Bar Chart")
    series = component.get("series", [])
    orientation = component.get("orientation", "vertical")
    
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
            
            if orientation == "horizontal":
                fig = px.bar(
                    df, 
                    x='Value', 
                    y='Category',
                    title=title,
                    color='Value',
                    color_continuous_scale='Blues',
                    orientation='h'
                )
                fig.update_layout(
                    height=400 + (len(names) * 30),  # Dynamic height
                    showlegend=False
                )
            else:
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

def _render_pie_chart_component(component):
    """Render pie chart component"""
    title = component.get("title", "Pie Chart")
    series = component.get("series", [])
    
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

def _render_line_chart_component(component):
    """Render line chart component"""
    title = component.get("title", "Line Chart")
    series = component.get("series", [])
    x_field = component.get("x_field", "date")
    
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

def _render_table_component(component):
    """Render table component"""
    title = component.get("title", "Table")
    header = component.get("headers", component.get("header", []))
    rows = component.get("rows", [])
    
    if header and rows:
        import pandas as pd
        
        df = pd.DataFrame(rows, columns=header)
        st.dataframe(df, use_container_width=True)

def _render_key_value_component(component):
    """Render key-value component"""
    title = component.get("title", "Parameters")
    items = component.get("items", [])
    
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

if __name__ == "__main__":
    main()
