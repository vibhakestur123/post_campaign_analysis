"""
Test Databricks Charts Connection
Quick test to verify Databricks connection and chart generation
"""

import sys
import os

# Add src to path
sys.path.append(os.path.join(os.path.dirname(__file__), 'src'))

def test_databricks_connection():
    """Test Databricks connection"""
    print("🔌 Testing Databricks Connection...")
    
    try:
        from src.database.databricks_client import databricks_client
        
        if databricks_client is None:
            print("❌ Databricks client not initialized")
            return False
        
        if databricks_client.test_connection():
            print("✅ Databricks connection successful")
            return True
        else:
            print("❌ Databricks connection failed")
            return False
            
    except Exception as e:
        print(f"❌ Error testing Databricks connection: {e}")
        return False

def test_chart_generation():
    """Test chart generation from Databricks"""
    print("\n📊 Testing Chart Generation...")
    
    try:
        from src.templates.campaign_charts import campaign_charts
        
        # Generate charts from Databricks
        charts_result = campaign_charts.generate_all_charts_from_databricks()
        charts = charts_result.get("charts", {})
        metadata = charts_result.get("metadata", {})
        
        if charts:
            print(f"✅ Successfully generated {len(charts)} charts")
            print(f"📊 Data source: {metadata.get('data_source', 'Unknown')}")
            print(f"📊 Data shape: {metadata.get('data_shape', (0, 0))}")
            
            # Show chart types
            print("\n📋 Generated Chart Types:")
            for chart_id, chart in charts.items():
                chart_type = chart.get("type", "unknown")
                title = chart.get("title", "No Title")
                print(f"  ✅ {chart_id}: {chart_type} - {title}")
            
            return True
        else:
            print("❌ No charts were generated")
            return False
            
    except Exception as e:
        print(f"❌ Error generating charts: {e}")
        return False

def main():
    """Main test function"""
    print("🧪 Databricks Charts Test")
    print("=" * 40)
    
    # Test connection
    connection_ok = test_databricks_connection()
    
    if connection_ok:
        # Test chart generation
        charts_ok = test_chart_generation()
        
        if charts_ok:
            print("\n🎉 All tests passed! Charts system is working with Databricks.")
            return True
        else:
            print("\n❌ Chart generation failed.")
            return False
    else:
        print("\n❌ Databricks connection failed.")
        return False

if __name__ == "__main__":
    success = main()
    exit(0 if success else 1)
