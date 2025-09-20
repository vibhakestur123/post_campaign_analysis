"""
Databricks SQL Connector Client
Handles connections and query execution to Databricks
"""

import logging
import pandas as pd
from typing import Tuple, Optional, Dict, Any
from databricks import sql
import os
from dotenv import load_dotenv

load_dotenv()

logger = logging.getLogger(__name__)

class DatabricksClient:
    """Client for executing SQL queries against Databricks"""
    
    def __init__(self):
        self.server_hostname = os.getenv("DATABRICKS_SERVER_HOSTNAME")
        self.http_path = os.getenv("DATABRICKS_HTTP_PATH") 
        self.access_token = os.getenv("DATABRICKS_ACCESS_TOKEN")
        self.catalog = os.getenv("DATABRICKS_CATALOG", "campaign")
        self.schema = os.getenv("DATABRICKS_SCHEMA", "gold")
        
        # Validate required configuration
        if not all([self.server_hostname, self.http_path, self.access_token]):
            logger.error("Missing required Databricks configuration")
            raise ValueError("Missing required Databricks configuration. Please check environment variables.")
        
        self.connection = None
        self._connect()
    
    def _connect(self):
        """Establish connection to Databricks"""
        try:
            self.connection = sql.connect(
                server_hostname=self.server_hostname,
                http_path=self.http_path,
                access_token=self.access_token
            )
            logger.info(f"Connected to Databricks at {self.server_hostname}")
        except Exception as e:
            logger.error(f"Failed to connect to Databricks: {e}")
            raise
    
    def execute_query(self, sql_query: str) -> Tuple[bool, Optional[pd.DataFrame], Optional[str]]:
        """
        Execute SQL query and return results
        
        Args:
            sql_query: SQL query string
            
        Returns:
            Tuple of (success, dataframe, error_message)
        """
        try:
            logger.info(f"Executing query: {sql_query[:100]}...")
            
            # Execute query using cursor instead of pandas.read_sql for better compatibility
            with self.connection.cursor() as cursor:
                cursor.execute(sql_query)
                
                # Get column names
                columns = [desc[0] for desc in cursor.description] if cursor.description else []
                
                # Fetch all results
                rows = cursor.fetchall()
                
                # Create DataFrame
                if rows:
                    df = pd.DataFrame(rows, columns=columns)
                else:
                    df = pd.DataFrame(columns=columns)
            
            logger.info(f"Query executed successfully, returned {len(df)} rows")
            return True, df, None
            
        except Exception as e:
            error_msg = f"Query execution failed: {str(e)}"
            logger.error(error_msg)
            return False, None, error_msg
    
    def test_connection(self) -> bool:
        """Test if connection is working"""
        try:
            test_query = "SELECT 1 as test"
            success, df, error = self.execute_query(test_query)
            return success and len(df) == 1
        except Exception as e:
            logger.error(f"Connection test failed: {e}")
            return False
    
    def get_table_info(self, table_name: str) -> Tuple[bool, Optional[pd.DataFrame], Optional[str]]:
        """
        Get information about a table
        
        Args:
            table_name: Name of the table (can include catalog.schema.table)
            
        Returns:
            Tuple of (success, dataframe with table info, error_message)
        """
        try:
            # Use DESCRIBE TABLE to get column information
            query = f"DESCRIBE TABLE {table_name}"
            return self.execute_query(query)
        except Exception as e:
            error_msg = f"Failed to get table info for {table_name}: {str(e)}"
            logger.error(error_msg)
            return False, None, error_msg
    
    def list_tables(self, catalog: Optional[str] = None, schema: Optional[str] = None) -> Tuple[bool, Optional[pd.DataFrame], Optional[str]]:
        """
        List available tables
        
        Args:
            catalog: Optional catalog name
            schema: Optional schema name
            
        Returns:
            Tuple of (success, dataframe with table list, error_message)
        """
        try:
            if catalog and schema:
                query = f"SHOW TABLES IN {catalog}.{schema}"
            elif catalog:
                query = f"SHOW TABLES IN {catalog}"
            else:
                query = "SHOW TABLES"
            
            return self.execute_query(query)
        except Exception as e:
            error_msg = f"Failed to list tables: {str(e)}"
            logger.error(error_msg)
            return False, None, error_msg
    
    def close(self):
        """Close the connection"""
        try:
            if self.connection:
                self.connection.close()
                logger.info("Databricks connection closed")
        except Exception as e:
            logger.error(f"Error closing connection: {e}")
    
    def __enter__(self):
        return self
    
    def __exit__(self, exc_type, exc_val, exc_tb):
        self.close()

# Global instance
try:
    databricks_client = DatabricksClient()
    logger.info("Databricks client initialized successfully")
except Exception as e:
    logger.error(f"Failed to initialize Databricks client: {e}")
    databricks_client = None
