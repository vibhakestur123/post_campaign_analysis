"""
Test script for Campaign Charts
Verifies all 12 chart types are generated correctly
"""

import pandas as pd
import sys
import os
import json

# Add src to path
sys.path.append(os.path.join(os.path.dirname(__file__), 'src'))

from src.templates.campaign_charts import campaign_charts

def test_charts():
    """Test all chart generation"""
    print("🧪 Testing Campaign Charts System with Databricks")
    print("=" * 50)
    
    # Test Databricks connection
    try:
        from src.database.databricks_client import databricks_client
        
        if databricks_client is None:
            print("❌ Databricks client not available")
            return False
        
        if databricks_client.test_connection():
            print("✅ Connected to Databricks successfully")
        else:
            print("❌ Failed to connect to Databricks")
            return False
            
    except Exception as e:
        print(f"❌ Error connecting to Databricks: {e}")
        return False
    
    # Generate all charts from Databricks
    try:
        charts_result = campaign_charts.generate_all_charts_from_databricks()
        charts = charts_result.get("charts", {})
        metadata = charts_result.get("metadata", {})
        
        print(f"✅ Generated {metadata.get('total_charts', 0)} charts from Databricks")
        print(f"📊 Data shape: {metadata.get('data_shape', (0, 0))}")
        print(f"📊 Data source: {metadata.get('data_source', 'Unknown')}")
        
    except Exception as e:
        print(f"❌ Error generating charts: {e}")
        return False
    
    # Test each chart type
    expected_charts = [
        "executive_summary",
        "campaign_performance", 
        "campaign_insights",
        "performance_bar",
        "device_performance",
        "performance_insights",
        "top_campaigns",
        "campaign_parameters",
        "format_effectiveness",
        "advertiser_performance",
        "demographic_analysis",
        "creative_performance"
    ]
    
    print("\n🔍 Testing Individual Charts:")
    print("-" * 30)
    
    all_passed = True
    for chart_id in expected_charts:
        chart = charts.get(chart_id)
        if chart:
            chart_type = chart.get("type", "unknown")
            title = chart.get("title", "No Title")
            print(f"✅ {chart_id}: {chart_type} - {title}")
        else:
            print(f"❌ {chart_id}: Missing")
            all_passed = False
    
    # Test chart data structure
    print("\n🔍 Testing Chart Data Structure:")
    print("-" * 35)
    
    for chart_id, chart in charts.items():
        required_fields = ["id", "type", "title", "description"]
        missing_fields = [field for field in required_fields if field not in chart]
        
        if missing_fields:
            print(f"❌ {chart_id}: Missing fields {missing_fields}")
            all_passed = False
        else:
            print(f"✅ {chart_id}: Structure valid")
    
    # Test specific chart types
    print("\n🔍 Testing Specific Chart Types:")
    print("-" * 35)
    
    # Test Executive Summary (Card)
    exec_summary = charts.get("executive_summary")
    if exec_summary and exec_summary.get("type") == "card":
        items = exec_summary.get("items", [])
        if len(items) >= 4:
            print("✅ Executive Summary: Card format with 4+ metrics")
        else:
            print("❌ Executive Summary: Insufficient metrics")
            all_passed = False
    else:
        print("❌ Executive Summary: Invalid format")
        all_passed = False
    
    # Test Campaign Performance (Table)
    campaign_perf = charts.get("campaign_performance")
    if campaign_perf and campaign_perf.get("type") == "table":
        headers = campaign_perf.get("headers", [])
        rows = campaign_perf.get("rows", [])
        if len(headers) >= 4 and len(rows) > 0:
            print("✅ Campaign Performance: Table format with data")
        else:
            print("❌ Campaign Performance: Insufficient table data")
            all_passed = False
    else:
        print("❌ Campaign Performance: Invalid format")
        all_passed = False
    
    # Test Device Performance (Pie)
    device_perf = charts.get("device_performance")
    if device_perf and device_perf.get("type") == "pie_chart":
        series = device_perf.get("series", [])
        if series and len(series[0].get("name", [])) > 0:
            print("✅ Device Performance: Pie chart with data")
        else:
            print("❌ Device Performance: No data in pie chart")
            all_passed = False
    else:
        print("❌ Device Performance: Invalid format")
        all_passed = False
    
    # Test Creative Performance (Line)
    creative_perf = charts.get("creative_performance")
    if creative_perf and creative_perf.get("type") == "line_chart":
        series = creative_perf.get("series", [])
        if series and len(series[0].get("data", [])) > 0:
            print("✅ Creative Performance: Line chart with data")
        else:
            print("❌ Creative Performance: No data in line chart")
            all_passed = False
    else:
        print("❌ Creative Performance: Invalid format")
        all_passed = False
    
    # Summary
    print("\n" + "=" * 50)
    if all_passed:
        print("🎉 All tests passed! Chart system is working correctly.")
        print(f"📊 Successfully generated {len(charts)} chart types")
        return True
    else:
        print("❌ Some tests failed. Please check the chart generation.")
        return False

def show_sample_data():
    """Show sample data from charts"""
    print("\n📊 Sample Chart Data:")
    print("=" * 30)
    
    try:
        charts_result = campaign_charts.generate_all_charts_from_databricks()
        charts = charts_result.get("charts", {})
        
        # Show Executive Summary sample
        exec_summary = charts.get("executive_summary")
        if exec_summary:
            print("\n📋 Executive Summary Sample:")
            for item in exec_summary.get("items", [])[:2]:  # Show first 2 items
                print(f"  {item.get('label', 'N/A')}: {item.get('value', 'N/A')}")
        
        # Show Campaign Performance sample
        campaign_perf = charts.get("campaign_performance")
        if campaign_perf:
            print("\n📊 Campaign Performance Sample:")
            rows = campaign_perf.get("rows", [])
            headers = campaign_perf.get("headers", [])
            if rows:
                print(f"  Headers: {headers}")
                print(f"  First Row: {rows[0]}")
        
        # Show Device Performance sample
        device_perf = charts.get("device_performance")
        if device_perf:
            print("\n🥧 Device Performance Sample:")
            series = device_perf.get("series", [])
            if series:
                names = series[0].get("name", [])
                values = series[0].get("value", [])
                print(f"  Devices: {names}")
                print(f"  Values: {values[:3]}...")  # Show first 3 values
        
    except Exception as e:
        print(f"❌ Error showing sample data: {e}")

if __name__ == "__main__":
    success = test_charts()
    if success:
        show_sample_data()
    
    print(f"\n{'✅ SUCCESS' if success else '❌ FAILED'}")
