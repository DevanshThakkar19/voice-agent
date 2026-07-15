"""
RAG Wrapper - Simple wrapper to expose your original RAG system to the voice agent
This keeps your RAG system completely unchanged - just makes it accessible
"""

import sys
from pathlib import Path
from typing import Dict, Optional

# Add rag_integration to path so we can import rag_system
RAG_INTEGRATION_PATH = Path(__file__).parent
if str(RAG_INTEGRATION_PATH) not in sys.path:
    sys.path.insert(0, str(RAG_INTEGRATION_PATH))

try:
    # Import your original RAG system exactly as it is
    # First ensure we can import from rag_system
    import rag_system
    from rag_system.pipeline import RAGPipeline
    from rag_system.agents.orchestrator import RetrievalOrchestrator
    
    RAG_AVAILABLE = True
    print("✅ RAG system loaded successfully")
except ImportError as e:
    import traceback
    print(f"⚠️ RAG system not available: {e}")
    traceback.print_exc()
    RAG_AVAILABLE = False
    RAGPipeline = None
    RetrievalOrchestrator = None


class RAGWrapper:
    """
    Simple wrapper around your original RAG system.
    Does NOT modify your RAG system - just exposes it to the voice agent.
    """
    
    def __init__(self):
        self.rag_available = RAG_AVAILABLE
        self.pipeline = None
        self.orchestrator = None
        
        if self.rag_available:
            try:
                # Initialize your original RAG system exactly as it was
                self.pipeline = RAGPipeline()
                self.orchestrator = RetrievalOrchestrator()
                print("✅ RAG system initialized - working exactly as your original project")
            except Exception as e:
                print(f"⚠️ Error initializing RAG system: {e}")
                self.rag_available = False
    
    def is_available(self) -> bool:
        """Check if RAG system is available"""
        return self.rag_available
    
    def ingest_file(self, file_path: str, metadata: Optional[Dict] = None) -> Dict:
        """
        Ingest a file - uses your original RAG pipeline exactly as it was
        """
        if not self.rag_available or not self.pipeline:
            return {
                "success": False,
                "error": "RAG system not available"
            }
        
        try:
            # Use your original pipeline method
            result = self.pipeline.ingest_and_index(file_path, metadata)
            return result
        except Exception as e:
            return {
                "success": False,
                "error": str(e)
            }
    
    def query(self, query_text: str, max_context_length: int = 4000) -> Dict:
        """
        Query the RAG system - uses your original orchestrator exactly as it was
        """
        if not self.rag_available or not self.orchestrator:
            return {
                "answer": None,
                "sources": [],
                "error": "RAG system not available"
            }
        
        try:
            # Use your original orchestrator method
            result = self.orchestrator.process_query(
                query=query_text,
                max_context_length=max_context_length
            )
            
            # Sanitize any enums for JSON serialization (only thing we need to do)
            return self._sanitize_for_json(result)
        except Exception as e:
            import traceback
            traceback.print_exc()
            return {
                "answer": None,
                "sources": [],
                "error": str(e)
            }
    
    def get_context_for_query(self, query_text: str, top_k: int = 3) -> str:
        """
        Get context for voice agent - extracts from your RAG system's results
        """
        result = self.query(query_text)
        
        if result.get("error"):
            return ""
        
        # Get context from search_results.results (your original format)
        search_results = result.get("search_results", {})
        results = search_results.get("results", [])
        
        if not results:
            return ""
        
        # Extract content from results
        context_parts = []
        for item in results[:top_k]:
            if isinstance(item, dict):
                content = (
                    item.get("content") or 
                    item.get("text") or 
                    item.get("payload", {}).get("text", "")
                )
                if content and isinstance(content, str) and content.strip():
                    context_parts.append(content.strip())
        
        return "\n\n".join(context_parts)
    
    def _sanitize_for_json(self, result: Dict) -> Dict:
        """
        Only sanitize enums for JSON - everything else stays as your original RAG returns it
        """
        if not isinstance(result, dict):
            return result
        
        sanitized = {}
        for key, value in result.items():
            if isinstance(value, dict):
                sanitized[key] = self._sanitize_for_json(value)
            elif isinstance(value, list):
                sanitized[key] = [
                    self._sanitize_for_json(item) if isinstance(item, dict) else item
                    for item in value
                ]
            elif hasattr(value, 'value') and hasattr(value, 'name'):
                # Enum - convert to value for JSON
                try:
                    sanitized[key] = value.value
                except:
                    sanitized[key] = str(value)
            else:
                sanitized[key] = value
        
        return sanitized
