"""
Session Manager for Streamlit Application
Handles user sessions, state management, and persistence
"""

import streamlit as st
import uuid
import logging
from typing import Any, Dict, List, Optional
from datetime import datetime, timedelta
from .redis_client import redis_client

logger = logging.getLogger(__name__)

class SessionManager:
    """Manages user sessions and state persistence"""
    
    def __init__(self):
        self.redis_client = redis_client
    
    def get_or_create_session(self) -> str:
        """Get existing session ID or create new one"""
        if 'session_id' not in st.session_state:
            st.session_state.session_id = str(uuid.uuid4())
            logger.info(f"Created new session: {st.session_state.session_id}")
        return st.session_state.session_id
    
    def save_session_state(self, key: str, value: Any) -> bool:
        """Save state to Redis"""
        session_id = self.get_or_create_session()
        return self.redis_client.set_session_data(session_id, key, value)
    
    def load_session_state(self, key: str, default: Any = None) -> Any:
        """Load state from Redis"""
        session_id = self.get_or_create_session()
        value = self.redis_client.get_session_data(session_id, key)
        return value if value is not None else default
    
    def initialize_session(self) -> Dict[str, Any]:
        """Initialize session with default values"""
        session_id = self.get_or_create_session()
        
        # Initialize default session state
        default_state = {
            "user_name": "Anonymous User",
            "consent_given": False,
            "consent_level": "none",
            "chat_history": [],
            "conversation_summary": "",
            "last_activity": datetime.now().isoformat(),
            "query_count": 0,
            "preferences": {
                "theme": "light",
                "chart_style": "default",
                "auto_consent": False
            }
        }
        
        # Load existing state or use defaults
        existing_state = self.redis_client.get_session_data(session_id, "state")
        if existing_state:
            # Merge with defaults
            for key, value in default_state.items():
                if key not in existing_state:
                    existing_state[key] = value
            state = existing_state
        else:
            state = default_state
        
        # Save initial state
        self.save_session_state("state", state)
        
        return state
    
    def update_session_state(self, updates: Dict[str, Any]) -> bool:
        """Update session state with new values"""
        session_id = self.get_or_create_session()
        current_state = self.load_session_state("state", {})
        
        # Update state
        current_state.update(updates)
        current_state["last_activity"] = datetime.now().isoformat()
        
        return self.save_session_state("state", current_state)
    
    def get_user_consent(self) -> Dict[str, Any]:
        """Get user consent information"""
        session_id = self.get_or_create_session()
        consent_data = self.redis_client.get_consent_data(session_id)
        
        if not consent_data:
            consent_data = {
                "consent_given": False,
                "consent_level": "none",
                "consent_timestamp": None,
                "consent_expiry": None,
                "auto_approve_count": 0
            }
        
        return consent_data
    
    def set_user_consent(self, consent_level: str, auto_approve: bool = False) -> bool:
        """Set user consent"""
        session_id = self.get_or_create_session()
        
        consent_data = {
            "consent_given": True,
            "consent_level": consent_level,
            "consent_timestamp": datetime.now().isoformat(),
            "consent_expiry": (datetime.now() + timedelta(hours=24)).isoformat(),
            "auto_approve": auto_approve,
            "auto_approve_count": 1 if auto_approve else 0
        }
        
        # Update session state
        self.update_session_state({
            "consent_given": True,
            "consent_level": consent_level
        })
        
        return self.redis_client.set_consent_data(session_id, consent_data)
    
    def increment_query_count(self) -> int:
        """Increment and return query count"""
        session_id = self.get_or_create_session()
        current_state = self.load_session_state("state", {})
        query_count = current_state.get("query_count", 0) + 1
        
        self.update_session_state({"query_count": query_count})
        return query_count
    
    def get_session_stats(self) -> Dict[str, Any]:
        """Get session statistics"""
        session_id = self.get_or_create_session()
        state = self.load_session_state("state", {})
        consent_data = self.get_user_consent()
        
        return {
            "session_id": session_id,
            "query_count": state.get("query_count", 0),
            "consent_level": consent_data.get("consent_level", "none"),
            "last_activity": state.get("last_activity"),
            "chat_messages": len(self.get_chat_history()),
            "session_duration": self._calculate_session_duration(state.get("last_activity"))
        }
    
    def _calculate_session_duration(self, last_activity: str) -> str:
        """Calculate session duration"""
        if not last_activity:
            return "Unknown"
        
        try:
            last_activity_dt = datetime.fromisoformat(last_activity)
            duration = datetime.now() - last_activity_dt
            
            if duration.days > 0:
                return f"{duration.days} days"
            elif duration.seconds > 3600:
                hours = duration.seconds // 3600
                return f"{hours} hours"
            elif duration.seconds > 60:
                minutes = duration.seconds // 60
                return f"{minutes} minutes"
            else:
                return f"{duration.seconds} seconds"
        except Exception:
            return "Unknown"
    
    def clear_session(self) -> bool:
        """Clear current session"""
        session_id = self.get_or_create_session()
        success = self.redis_client.clear_session(session_id)
        
        if success:
            # Clear Streamlit session state
            for key in list(st.session_state.keys()):
                if key != 'session_id':  # Keep session_id for new session
                    del st.session_state[key]
        
        return success
    
    def extend_session(self) -> bool:
        """Extend session expiration"""
        session_id = self.get_or_create_session()
        return self.redis_client.extend_session(session_id)

# Global session manager instance
session_manager = SessionManager()
