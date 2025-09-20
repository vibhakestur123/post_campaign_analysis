"""
Chat State Management
Handles conversation history, context, and memory
"""

import logging
from typing import List, Dict, Any, Optional
from datetime import datetime
from .redis_client import redis_client

logger = logging.getLogger(__name__)

class ChatStateManager:
    """Manages chat state and conversation history"""
    
    def __init__(self):
        self.redis_client = redis_client
        self.conversation_summary_limit = 5  # Keep last 5 conversation summaries
    
    def add_message(self, session_id: str, role: str, content: str, metadata: Optional[Dict] = None) -> bool:
        """Add a message to chat history"""
        message = {
            "role": role,  # 'user' or 'assistant'
            "content": content,
            "timestamp": datetime.now().isoformat(),
            "metadata": metadata or {}
        }
        
        return self.redis_client.add_chat_message(session_id, message)
    
    def get_chat_history(self, session_id: str, limit: int = 20) -> List[Dict[str, Any]]:
        """Get chat history for a session"""
        return self.redis_client.get_chat_history(session_id, limit)
    
    def get_conversation_context(self, session_id: str, limit: int = 10) -> str:
        """Get conversation context as formatted string"""
        messages = self.get_chat_history(session_id, limit)
        
        context = []
        for message in messages:
            role = message.get("role", "unknown")
            content = message.get("content", "")
            timestamp = message.get("timestamp", "")
            
            # Format timestamp
            try:
                dt = datetime.fromisoformat(timestamp)
                formatted_time = dt.strftime("%H:%M")
            except:
                formatted_time = "Unknown"
            
            context.append(f"[{formatted_time}] {role.title()}: {content}")
        
        return "\n".join(context)
    
    def get_recent_messages(self, session_id: str, count: int = 5) -> List[Dict[str, Any]]:
        """Get recent messages for context"""
        return self.get_chat_history(session_id, count)
    
    def update_conversation_summary(self, session_id: str, summary: str) -> bool:
        """Update conversation summary"""
        return self.redis_client.set_conversation_summary(session_id, summary)
    
    def get_conversation_summary(self, session_id: str) -> Optional[str]:
        """Get conversation summary"""
        return self.redis_client.get_conversation_summary(session_id)
    
    def get_conversation_summary_for_llm(self, session_id: str) -> str:
        """Get formatted conversation summary for LLM context"""
        summary = self.get_conversation_summary(session_id)
        recent_messages = self.get_recent_messages(session_id, 3)
        
        context_parts = []
        
        if summary:
            context_parts.append(f"Previous conversation summary: {summary}")
        
        if recent_messages:
            context_parts.append("Recent conversation:")
            for msg in recent_messages:
                role = msg.get("role", "unknown")
                content = msg.get("content", "")
                context_parts.append(f"- {role.title()}: {content}")
        
        return "\n".join(context_parts) if context_parts else "No previous conversation context."
    
    def clear_chat_history(self, session_id: str) -> bool:
        """Clear chat history for a session"""
        try:
            redis_key = f"chat:{session_id}:messages"
            return bool(self.redis_client.redis_client.delete(redis_key))
        except Exception as e:
            logger.error(f"Error clearing chat history: {e}")
            return False
    
    def get_chat_statistics(self, session_id: str) -> Dict[str, Any]:
        """Get chat statistics"""
        messages = self.get_chat_history(session_id, 100)  # Get more for stats
        
        user_messages = [msg for msg in messages if msg.get("role") == "user"]
        assistant_messages = [msg for msg in messages if msg.get("role") == "assistant"]
        
        return {
            "total_messages": len(messages),
            "user_messages": len(user_messages),
            "assistant_messages": len(assistant_messages),
            "conversation_duration": self._calculate_conversation_duration(messages),
            "last_message_time": messages[0].get("timestamp") if messages else None
        }
    
    def _calculate_conversation_duration(self, messages: List[Dict[str, Any]]) -> str:
        """Calculate conversation duration"""
        if len(messages) < 2:
            return "0 minutes"
        
        try:
            first_message = messages[-1]  # Oldest message
            last_message = messages[0]    # Newest message
            
            first_time = datetime.fromisoformat(first_message.get("timestamp", ""))
            last_time = datetime.fromisoformat(last_message.get("timestamp", ""))
            
            duration = last_time - first_time
            
            if duration.days > 0:
                return f"{duration.days} days, {duration.seconds // 3600} hours"
            elif duration.seconds > 3600:
                hours = duration.seconds // 3600
                minutes = (duration.seconds % 3600) // 60
                return f"{hours}h {minutes}m"
            else:
                minutes = duration.seconds // 60
                return f"{minutes} minutes"
        except Exception:
            return "Unknown"
    
    def export_chat_history(self, session_id: str, format: str = "json") -> str:
        """Export chat history in specified format"""
        messages = self.get_chat_history(session_id, 1000)  # Get all messages
        
        if format.lower() == "json":
            import json
            return json.dumps(messages, indent=2, default=str)
        elif format.lower() == "txt":
            context = self.get_conversation_context(session_id, 1000)
            return context
        else:
            raise ValueError(f"Unsupported export format: {format}")

# Global chat state manager instance
chat_state_manager = ChatStateManager()

