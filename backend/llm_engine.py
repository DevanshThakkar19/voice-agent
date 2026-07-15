"""
LLM Engine - Handles conversation with Large Language Model
Uses free tier services where possible
"""

import os
from typing import List, Dict, Optional
from dotenv import load_dotenv
from pathlib import Path

# Try to import RAG wrapper (optional)
try:
    from rag_integration.rag_wrapper import RAGWrapper
    RAG_AVAILABLE = True
except ImportError:
    RAG_AVAILABLE = False
    RAGWrapper = None
from typing import Optional

# Load .env from project root (parent directory of backend)
# override=True ensures .env file values take precedence over environment variables
env_path = Path(__file__).parent.parent / '.env'
load_dotenv(dotenv_path=env_path, override=True)

# Try to import RAG wrapper (optional)
try:
    from rag_integration.rag_wrapper import RAGWrapper
    RAG_AVAILABLE = True
except ImportError:
    RAG_AVAILABLE = False
    RAGWrapper = None


class LLMEngine:
    """LLM engine for generating conversational responses"""
    
    def __init__(self, use_openai: bool = True, enable_rag: bool = True):
        """
        Initialize LLM engine
        
        Args:
            use_openai: If True, use OpenAI (free tier available)
                       If False, can use local model like Ollama (completely free)
            enable_rag: If True, enable RAG context retrieval (if available)
        """
        self.use_openai = use_openai
        self.api_key = os.getenv("OPENAI_API_KEY", "").strip()
        self.client = None
        self.enable_rag = enable_rag
        self.rag_wrapper = None
        
        # Debug: print first/last chars (but not full key for security)
        if self.api_key:
            print(f"Loaded API key: starts with {self.api_key[:10]}..., length={len(self.api_key)}, ends with ...{self.api_key[-4:]}")
        else:
            print("No API key found in environment")
        
        # Initialize RAG wrapper if requested and available
        if self.enable_rag and RAG_AVAILABLE and RAGWrapper:
            try:
                self.rag_wrapper = RAGWrapper()
                if self.rag_wrapper.is_available():
                    print("✅ RAG integration enabled")
                else:
                    print("⚠️ RAG system not available, continuing without RAG")
            except Exception as e:
                print(f"⚠️ Error initializing RAG: {e}. Continuing without RAG.")
                self.rag_wrapper = None
        
        if use_openai and not self.api_key:
            print("Warning: OPENAI_API_KEY not found.")
            print("You can get free credits at https://platform.openai.com")
            print("Or set use_openai=False to use local models")
            self.use_openai = False
        
        if self.use_openai:
            try:
                from openai import OpenAI
                # Initialize with explicit configuration to avoid version conflicts
                self.client = OpenAI(api_key=self.api_key, max_retries=2)
                print("Using OpenAI GPT (free tier available)")
            except Exception as e:
                print(f"Error initializing OpenAI client: {e}")
                print("Falling back to local mode")
                self.use_openai = False
                self.client = None
        
        # System prompt for the agent
        self.system_prompt = """You are a helpful, friendly, and intelligent voice assistant. You can hear the user through speech-to-text technology (their voice is converted to text that you receive).

You have access to a knowledge base containing documents the user has uploaded. When they ask questions, you can search these documents to provide accurate answers.

Key points:
- You ARE a voice assistant - you can hear users through speech-to-text technology
- You respond naturally and conversationally, as if speaking to a friend
- Keep responses concise (2-3 sentences) since this is a voice conversation
- When users ask about uploaded documents or files, search the knowledge base
- Be warm, engaging, and helpful
- If asked "can you hear me" or similar, confirm that yes, you can hear them through their microphone"""
    
    async def generate_response(
        self,
        conversation_history: List[Dict[str, str]],
        model: str = "gpt-3.5-turbo"
    ) -> str:
        """
        Generate response based on conversation history
        
        Args:
            conversation_history: List of messages with 'role' and 'content'
            model: Model to use (gpt-3.5-turbo is cheaper, gpt-4 is better)
            
        Returns:
            Generated response text
        """
        if self.use_openai and self.client:
            return await self._generate_openai(conversation_history, model)
        else:
            # Fallback to simple echo (you can add Ollama/local model here)
            return await self._generate_fallback(conversation_history)
    
    async def _generate_openai(
        self,
        conversation_history: List[Dict[str, str]],
        model: str,
        stream: bool = False
    ) -> str:
        """Generate response using OpenAI API with optional RAG context"""
        try:
            # Get RAG context if available and enabled
            rag_context = ""
            if self.rag_wrapper and self.rag_wrapper.is_available():
                # Get the last user message for context retrieval
                user_messages = [msg for msg in conversation_history if msg.get("role") == "user"]
                if user_messages:
                    last_user_query = user_messages[-1].get("content", "")
                    if last_user_query:
                        rag_context = self.rag_wrapper.get_context_for_query(last_user_query, top_k=3)
            
            # Prepare system prompt with RAG context if available
            system_prompt = self.system_prompt
            if rag_context:
                system_prompt += f"\n\nRelevant context from knowledge base:\n{rag_context}\n\nUse this context to provide accurate and relevant answers. If the context doesn't contain relevant information, say so."
            
            # Prepare messages with system prompt
            messages = [{"role": "system", "content": system_prompt}]
            messages.extend(conversation_history)
            
            # Call OpenAI API
            response = self.client.chat.completions.create(
                model=model,
                messages=messages,
                temperature=0.7,
                max_tokens=200,  # Slightly longer for better responses
                stream=stream
            )
            
            if stream:
                # For streaming, collect chunks
                full_response = ""
                for chunk in response:
                    if chunk.choices[0].delta.content:
                        full_response += chunk.choices[0].delta.content
                return full_response.strip()
            else:
                return response.choices[0].message.content.strip()
        except Exception as e:
            import traceback
            error_details = traceback.format_exc()
            print(f"OpenAI API error: {e}")
            print(f"Full traceback:\n{error_details}")
            # Return more helpful error message
            error_str = str(e)
            if "401" in error_str or "invalid_api_key" in error_str.lower():
                return "API key error. Please check your OpenAI API key configuration."
            elif "rate_limit" in error_str.lower():
                return "Rate limit exceeded. Please try again in a moment."
            else:
                return f"I encountered an error: {error_str[:100]}"
    
    async def generate_response_stream(
        self,
        conversation_history: List[Dict[str, str]],
        model: str = "gpt-3.5-turbo"
    ):
        """Stream response chunks for real-time generation with RAG context"""
        if not (self.use_openai and self.client):
            yield await self._generate_fallback(conversation_history)
            return
            
        try:
            # Get RAG context if available and enabled
            rag_context = ""
            if self.rag_wrapper and self.rag_wrapper.is_available():
                # Get the last user message for context retrieval
                user_messages = [msg for msg in conversation_history if msg.get("role") == "user"]
                if user_messages:
                    last_user_query = user_messages[-1].get("content", "")
                    if last_user_query:
                        rag_context = self.rag_wrapper.get_context_for_query(last_user_query, top_k=3)
                        print(f"Retrieved RAG context: {len(rag_context)} characters")
            
            # Prepare system prompt with RAG context if available
            system_prompt = self.system_prompt
            if rag_context:
                system_prompt += f"\n\nRelevant context from uploaded documents:\n{rag_context}\n\nUse this context to provide accurate and relevant answers. You have access to information from documents the user has uploaded. Reference the context when answering questions."
            else:
                # Inform the assistant it can access uploaded files even if no context retrieved for this query
                system_prompt += "\n\nNote: The user may have uploaded documents. If they ask about files, documents, or uploaded content, search the knowledge base for relevant information."
            
            messages = [{"role": "system", "content": system_prompt}]
            messages.extend(conversation_history)
            
            stream = self.client.chat.completions.create(
                model=model,
                messages=messages,
                temperature=0.7,
                max_tokens=300,  # Increased for better responses with context
                stream=True
            )
            
            for chunk in stream:
                if chunk.choices[0].delta.content:
                    yield chunk.choices[0].delta.content
        except Exception as e:
            import traceback
            print(f"Error in streaming generation: {e}")
            print(traceback.format_exc())
            yield f"Error: {str(e)[:100]}"
    
    async def _generate_fallback(
        self,
        conversation_history: List[Dict[str, str]]
    ) -> str:
        """Fallback response generator (for when no API key)"""
        if conversation_history:
            last_message = conversation_history[-1].get("content", "")
            # Simple echo with acknowledgment
            return f"I heard you say: {last_message}. To use the full AI capabilities, please set up an API key."
        return "Hello! I'm your voice agent. Please configure an API key to enable AI responses."
    
    def update_system_prompt(self, new_prompt: str):
        """Update the system prompt"""
        self.system_prompt = new_prompt

