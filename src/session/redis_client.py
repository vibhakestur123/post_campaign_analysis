"""
Redis Client for Session Management
Handles Redis connection and basic operations
"""

import redis
import json
import logging
from typing import Any, Dict, List, Optional, Union
from datetime import datetime, timedelta
import os
from dotenv import load_dotenv

load_dotenv()

logger = logging.getLogger(__name__)

class RedisClient:
    """Redis client for session and chat state management"""
    
    def __init__(self):
        self.host = os.getenv("REDIS_HOST", "localhost")
        self.port = int(os.getenv("REDIS_PORT", 6379))
        self.password = os.getenv("REDIS_PASSWORD", "")
        self.db = int(os.getenv("REDIS_DB", 0))
        self.session_timeout = int(os.getenv("SESSION_TIMEOUT", 3600))  # 1 hour
        
        try:
            self.redis_client = redis.Redis(
                host=self.host,
                port=self.port,
                password=self.password if self.password else None,
                db=self.db,
                decode_responses=True,
                socket_connect_timeout=5,
                socket_timeout=5
            )
            # Test connection
            self.redis_client.ping()
            logger.info(f"Connected to Redis at {self.host}:{self.port}")
        except Exception as e:
            logger.error(f"Failed to connect to Redis: {e}")
            raise
    
    def set_session_data(self, session_id: str, key: str, value: Any, ttl: Optional[int] = None) -> bool:
        """Set session data with optional TTL"""
        try:
            redis_key = f"session:{session_id}:{key}"
            serialized_value = json.dumps(value, default=str)
            ttl = ttl or self.session_timeout
            return self.redis_client.setex(redis_key, ttl, serialized_value)
        except Exception as e:
            logger.error(f"Error setting session data: {e}")
            return False
    
    def get_session_data(self, session_id: str, key: str) -> Any:
        """Get session data"""
        try:
            redis_key = f"session:{session_id}:{key}"
            data = self.redis_client.get(redis_key)
            if data:
                return json.loads(data)
            return None
        except Exception as e:
            logger.error(f"Error getting session data: {e}")
            return None
    
    def delete_session_data(self, session_id: str, key: str) -> bool:
        """Delete specific session data"""
        try:
            redis_key = f"session:{session_id}:{key}"
            return bool(self.redis_client.delete(redis_key))
        except Exception as e:
            logger.error(f"Error deleting session data: {e}")
            return False
    
    def clear_session(self, session_id: str) -> bool:
        """Clear all session data"""
        try:
            pattern = f"session:{session_id}:*"
            keys = self.redis_client.keys(pattern)
            if keys:
                return bool(self.redis_client.delete(*keys))
            return True
        except Exception as e:
            logger.error(f"Error clearing session: {e}")
            return False
    
    def add_chat_message(self, session_id: str, message: Dict[str, Any]) -> bool:
        """Add a chat message to the conversation history"""
        try:
            redis_key = f"chat:{session_id}:messages"
            message["timestamp"] = datetime.now().isoformat()
            serialized_message = json.dumps(message)
            
            # Add to list (FIFO)
            self.redis_client.lpush(redis_key, serialized_message)
            
            # Trim to limit (keep last 50 messages)
            chat_limit = int(os.getenv("CHAT_HISTORY_LIMIT", 50))
            self.redis_client.ltrim(redis_key, 0, chat_limit - 1)
            
            # Set expiration
            self.redis_client.expire(redis_key, self.session_timeout)
            
            return True
        except Exception as e:
            logger.error(f"Error adding chat message: {e}")
            return False
    
    def get_chat_history(self, session_id: str, limit: int = 10) -> List[Dict[str, Any]]:
        """Get chat history for a session"""
        try:
            redis_key = f"chat:{session_id}:messages"
            messages = self.redis_client.lrange(redis_key, 0, limit - 1)
            
            chat_history = []
            for message in messages:
                try:
                    chat_history.append(json.loads(message))
                except json.JSONDecodeError:
                    continue
            
            return chat_history
        except Exception as e:
            logger.error(f"Error getting chat history: {e}")
            return []
    
    def set_conversation_summary(self, session_id: str, summary: str) -> bool:
        """Set conversation summary"""
        try:
            redis_key = f"chat:{session_id}:summary"
            return self.redis_client.setex(redis_key, self.session_timeout, summary)
        except Exception as e:
            logger.error(f"Error setting conversation summary: {e}")
            return False
    
    def get_conversation_summary(self, session_id: str) -> Optional[str]:
        """Get conversation summary"""
        try:
            redis_key = f"chat:{session_id}:summary"
            return self.redis_client.get(redis_key)
        except Exception as e:
            logger.error(f"Error getting conversation summary: {e}")
            return None
    
    def set_consent_data(self, session_id: str, consent_data: Dict[str, Any]) -> bool:
        """Set user consent data"""
        try:
            redis_key = f"consent:{session_id}"
            serialized_data = json.dumps(consent_data)
            # Consent data expires in 24 hours
            return self.redis_client.setex(redis_key, 86400, serialized_data)
        except Exception as e:
            logger.error(f"Error setting consent data: {e}")
            return False
    
    def get_consent_data(self, session_id: str) -> Optional[Dict[str, Any]]:
        """Get user consent data"""
        try:
            redis_key = f"consent:{session_id}"
            data = self.redis_client.get(redis_key)
            if data:
                return json.loads(data)
            return None
        except Exception as e:
            logger.error(f"Error getting consent data: {e}")
            return None
    
    def extend_session(self, session_id: str) -> bool:
        """Extend session expiration"""
        try:
            pattern = f"session:{session_id}:*"
            keys = self.redis_client.keys(pattern)
            for key in keys:
                self.redis_client.expire(key, self.session_timeout)
            return True
        except Exception as e:
            logger.error(f"Error extending session: {e}")
            return False
    
    def get_session_info(self, session_id: str) -> Dict[str, Any]:
        """Get session information"""
        try:
            pattern = f"session:{session_id}:*"
            keys = self.redis_client.keys(pattern)
            
            session_info = {
                "session_id": session_id,
                "keys_count": len(keys),
                "keys": [key.replace(f"session:{session_id}:", "") for key in keys],
                "ttl": {}
            }
            
            # Get TTL for each key
            for key in keys:
                ttl = self.redis_client.ttl(key)
                session_info["ttl"][key.replace(f"session:{session_id}:", "")] = ttl
            
            return session_info
        except Exception as e:
            logger.error(f"Error getting session info: {e}")
            return {"session_id": session_id, "error": str(e)}
    
    def health_check(self) -> bool:
        """Check Redis connection health"""
        try:
            return self.redis_client.ping()
        except Exception as e:
            logger.error(f"Redis health check failed: {e}")
            return False

# Global Redis client instance
redis_client = RedisClient()

