"""
Conversation Manager - Handles conversation history and context
"""

from typing import List, Dict
from datetime import datetime


class ConversationManager:
    """Manages conversation history and context"""
    
    def __init__(self, max_history: int = 20):
        """
        Initialize conversation manager
        
        Args:
            max_history: Maximum number of messages to keep in history
        """
        self.conversation_history: List[Dict[str, str]] = []
        self.max_history = max_history
        self.session_start = datetime.now()
    
    def add_user_message(self, text: str):
        """Add user message to conversation history"""
        self.conversation_history.append({
            "role": "user",
            "content": text,
            "timestamp": datetime.now().isoformat()
        })
        self._trim_history()
    
    def add_agent_message(self, text: str):
        """Add agent message to conversation history"""
        self.conversation_history.append({
            "role": "assistant",
            "content": text,
            "timestamp": datetime.now().isoformat()
        })
        self._trim_history()
    
    def get_conversation_history(self) -> List[Dict[str, str]]:
        """Get conversation history in format suitable for LLM"""
        # Return only role and content for LLM
        return [
            {"role": msg["role"], "content": msg["content"]}
            for msg in self.conversation_history
        ]
    
    def get_full_history(self) -> List[Dict[str, str]]:
        """Get full conversation history with timestamps"""
        return self.conversation_history.copy()
    
    def clear_history(self):
        """Clear conversation history"""
        self.conversation_history = []
        self.session_start = datetime.now()
    
    def _trim_history(self):
        """Trim history to max_history length"""
        if len(self.conversation_history) > self.max_history:
            # Keep the most recent messages
            self.conversation_history = self.conversation_history[-self.max_history:]
    
    def get_session_stats(self) -> Dict:
        """Get statistics about the current session"""
        user_messages = sum(1 for msg in self.conversation_history if msg["role"] == "user")
        agent_messages = sum(1 for msg in self.conversation_history if msg["role"] == "assistant")
        
        return {
            "total_messages": len(self.conversation_history),
            "user_messages": user_messages,
            "agent_messages": agent_messages,
            "session_duration": (datetime.now() - self.session_start).total_seconds()
        }








