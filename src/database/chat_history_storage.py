"""
Chat History Storage in Databricks
Stores chat conversations in the chat_history table
"""

import logging
import json
import uuid
from typing import List, Dict, Any, Optional
from datetime import datetime
from src.database.databricks_client import databricks_client

logger = logging.getLogger(__name__)

class ChatHistoryStorage:
    """Handles storing chat history in Databricks chat_history table"""
    
    def __init__(self):
        self.table_name = "campaign.gold.chat_history"
    
    def store_chat_session(self, user_id: str, messages: List[Dict[str, Any]], 
                          start_time: Optional[datetime] = None, 
                          end_time: Optional[datetime] = None) -> bool:
        """
        Store a complete chat session in the chat_history table
        
        Args:
            user_id: User identifier
            messages: List of message dictionaries
            start_time: Session start time (defaults to now)
            end_time: Session end time (defaults to now)
            
        Returns:
            bool: True if successful, False otherwise
        """
        try:
            if databricks_client is None:
                logger.error("Databricks client not available")
                return False
            
            # Generate UUID for session_id
            session_uuid = str(uuid.uuid4())
            
            # Set timestamps
            if start_time is None:
                start_time = datetime.now()
            if end_time is None:
                end_time = datetime.now()
            
            # Count interactions (user messages)
            interaction_count = len([msg for msg in messages if msg.get("role") == "user"])
            
            # Prepare message text as JSON
            message_text_json = json.dumps({
                "messages": messages,
                "total_messages": len(messages),
                "user_messages": interaction_count,
                "assistant_messages": len(messages) - interaction_count
            }, indent=2)
            
            # Insert into chat_history table
            insert_query = f"""
            INSERT INTO {self.table_name} (
                user_id,
                start_time,
                end_time,
                session_id,
                message_type,
                message_text,
                interaction_count,
                start_date
            ) VALUES (
                '{user_id}',
                '{start_time.isoformat()}',
                '{end_time.isoformat()}',
                '{session_uuid}',
                'chat_session',
                '{message_text_json.replace("'", "''")}',
                {interaction_count},
                '{start_time.date()}'
            )
            """
            
            logger.info(f"Storing chat session with {len(messages)} messages")
            success, _, error = databricks_client.execute_query(insert_query)
            
            if success:
                logger.info(f"Chat session stored successfully with session_id: {session_uuid}")
                return True
            else:
                logger.error(f"Failed to store chat session: {error}")
                return False
                
        except Exception as e:
            logger.error(f"Error storing chat session: {e}")
            return False
    
    def store_single_message(self, user_id: str, message: Dict[str, Any], 
                           message_type: str = "single_message",
                           session_id: Optional[str] = None) -> bool:
        """
        Store a single message in the chat_history table
        
        Args:
            user_id: User identifier
            message: Message dictionary with role, content, timestamp, etc.
            message_type: Type of message (user, assistant, etc.)
            session_id: Session ID (generates new UUID if not provided)
            
        Returns:
            bool: True if successful, False otherwise
        """
        try:
            if databricks_client is None:
                logger.error("Databricks client not available")
                return False
            
            # Generate UUID for session_id if not provided
            if session_id is None:
                session_id = str(uuid.uuid4())
            
            # Get timestamp from message or use current time
            timestamp = message.get("timestamp", datetime.now().isoformat())
            try:
                message_time = datetime.fromisoformat(timestamp)
            except:
                message_time = datetime.now()
            
            # Prepare message text as JSON
            message_text_json = json.dumps(message, indent=2)
            
            # Insert into chat_history table
            insert_query = f"""
            INSERT INTO {self.table_name} (
                user_id,
                start_time,
                end_time,
                session_id,
                message_type,
                message_text,
                interaction_count,
                start_date
            ) VALUES (
                '{user_id}',
                '{message_time.isoformat()}',
                '{message_time.isoformat()}',
                '{session_id}',
                '{message_type}',
                '{message_text_json.replace("'", "''")}',
                {1 if message.get("role") == "user" else 0},
                '{message_time.date()}'
            )
            """
            
            logger.info(f"Storing single message of type: {message_type}")
            success, _, error = databricks_client.execute_query(insert_query)
            
            if success:
                logger.info(f"Single message stored successfully with session_id: {session_id}")
                return True
            else:
                logger.error(f"Failed to store single message: {error}")
                return False
                
        except Exception as e:
            logger.error(f"Error storing single message: {e}")
            return False
    
    def get_chat_history(self, user_id: str, limit: int = 100) -> List[Dict[str, Any]]:
        """
        Retrieve chat history for a user
        
        Args:
            user_id: User identifier
            limit: Maximum number of records to retrieve
            
        Returns:
            List of chat history records
        """
        try:
            if databricks_client is None:
                logger.error("Databricks client not available")
                return []
            
            query = f"""
            SELECT 
                user_id,
                start_time,
                end_time,
                session_id,
                message_type,
                message_text,
                interaction_count,
                start_date
            FROM {self.table_name}
            WHERE user_id = '{user_id}'
            ORDER BY start_time DESC
            LIMIT {limit}
            """
            
            success, df, error = databricks_client.execute_query(query)
            
            if success and df is not None:
                # Convert DataFrame to list of dictionaries
                records = df.to_dict('records')
                logger.info(f"Retrieved {len(records)} chat history records for user: {user_id}")
                return records
            else:
                logger.error(f"Failed to retrieve chat history: {error}")
                return []
                
        except Exception as e:
            logger.error(f"Error retrieving chat history: {e}")
            return []
    
    def get_session_messages(self, session_id: str) -> List[Dict[str, Any]]:
        """
        Retrieve all messages for a specific session
        
        Args:
            session_id: Session UUID
            
        Returns:
            List of messages from the session
        """
        try:
            if databricks_client is None:
                logger.error("Databricks client not available")
                return []
            
            query = f"""
            SELECT message_text
            FROM {self.table_name}
            WHERE session_id = '{session_id}'
            ORDER BY start_time ASC
            """
            
            success, df, error = databricks_client.execute_query(query)
            
            if success and df is not None:
                messages = []
                for _, row in df.iterrows():
                    try:
                        message_data = json.loads(row['message_text'])
                        if isinstance(message_data, dict) and 'messages' in message_data:
                            # Chat session format
                            messages.extend(message_data['messages'])
                        else:
                            # Single message format
                            messages.append(message_data)
                    except json.JSONDecodeError as e:
                        logger.error(f"Error parsing message JSON: {e}")
                        continue
                
                logger.info(f"Retrieved {len(messages)} messages for session: {session_id}")
                return messages
            else:
                logger.error(f"Failed to retrieve session messages: {error}")
                return []
                
        except Exception as e:
            logger.error(f"Error retrieving session messages: {e}")
            return []

# Global instance
chat_history_storage = ChatHistoryStorage()
