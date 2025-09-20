#!/usr/bin/env python3
"""
Test script for Databricks connection
"""

import os
import sys
from dotenv import load_dotenv

# Add src to path
sys.path.append(os.path.join(os.path.dirname(__file__), 'src'))

def test_databricks_connection():
    """Test Databricks connection"""
    try:
        load_dotenv()
        
        # Check environment variables
        required_vars = [
            "DATABRICKS_SERVER_HOSTNAME",
            "DATABRICKS_HTTP_PATH", 
            "DATABRICKS_ACCESS_TOKEN"
        ]
        
        missing_vars = []
        for var in required_vars:
            if not os.getenv(var):
                missing_vars.append(var)
        
        if missing_vars:
            print(f"❌ Missing environment variables: {', '.join(missing_vars)}")
            print("Please create a .env file with your Databricks credentials")
            return False
        
        # Test import
        from src.database.databricks_client import databricks_client
        
        if databricks_client is None:
            print("❌ Databricks client failed to initialize")
            return False
        
        # Test connection
        if databricks_client.test_connection():
            print("✅ Databricks connection successful!")
            
            # Test a simple query
            success, df, error = databricks_client.execute_query("SELECT 1 as test")
            if success and len(df) == 1:
                print("✅ Test query executed successfully")
                return True
            else:
                print(f"❌ Test query failed: {error}")
                return False
        else:
            print("❌ Databricks connection test failed")
            return False
            
    except Exception as e:
        print(f"❌ Error testing Databricks connection: {e}")
        return False

if __name__ == "__main__":
    print("Testing Databricks connection...")
    success = test_databricks_connection()
    sys.exit(0 if success else 1)
