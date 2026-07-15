"""
RAG API endpoints for voice agent
Handles file uploads and RAG operations
"""

from fastapi import APIRouter, HTTPException
from fastapi.responses import JSONResponse
from typing import Optional
import os
import tempfile
from pathlib import Path

# Make file upload optional
try:
    from fastapi import UploadFile, File
    FILE_UPLOAD_AVAILABLE = True
except ImportError:
    FILE_UPLOAD_AVAILABLE = False
    # Create dummy types for when multipart not installed
    class UploadFile:
        pass
    class File:
        @staticmethod
        def __call__(*args, **kwargs):
            pass

try:
    from rag_integration.rag_wrapper import RAGWrapper
    RAG_AVAILABLE = True
except ImportError:
    RAG_AVAILABLE = False
    RAGWrapper = None

router = APIRouter(prefix="/rag", tags=["RAG"])

# Initialize RAG wrapper
rag_wrapper = None
if RAG_AVAILABLE and RAGWrapper:
    try:
        rag_wrapper = RAGWrapper()
    except Exception as e:
        print(f"Warning: Could not initialize RAG wrapper: {e}")

UPLOAD_DIR = Path(__file__).parent.parent / "uploads"
UPLOAD_DIR.mkdir(parents=True, exist_ok=True)


@router.get("/status")
async def get_rag_status():
    """Check if RAG system is available"""
    if not rag_wrapper:
        return JSONResponse({
            "available": False,
            "message": "RAG system not initialized"
        })
    
    return JSONResponse({
        "available": rag_wrapper.is_available(),
        "message": "RAG system ready" if rag_wrapper.is_available() else "RAG system not available"
    })


@router.post("/upload")
async def upload_file(file: UploadFile = File(...) if FILE_UPLOAD_AVAILABLE else None):
    """
    Upload a file to be ingested into the RAG system
    
    Supported formats: PDF, TXT, DOCX, JPG, PNG, MP3, WAV, MP4
    """
    if not FILE_UPLOAD_AVAILABLE:
        raise HTTPException(
            status_code=503,
            detail="File upload not available. Install python-multipart: pip install python-multipart"
        )
    
    if not file:
        raise HTTPException(status_code=400, detail="No file provided")
    
    if not rag_wrapper or not rag_wrapper.is_available():
        raise HTTPException(
            status_code=503,
            detail="RAG system is not available"
        )
    
    # Save uploaded file temporarily
    file_extension = Path(file.filename).suffix.lower()
    allowed_extensions = ['.pdf', '.txt', '.docx', '.jpg', '.jpeg', '.png', '.mp3', '.wav', '.mp4', '.avi']
    
    if file_extension not in allowed_extensions:
        raise HTTPException(
            status_code=400,
            detail=f"File type {file_extension} not supported. Allowed: {', '.join(allowed_extensions)}"
        )
    
    try:
        # Save file with absolute path
        file_path = UPLOAD_DIR / file.filename
        # Ensure upload directory exists
        UPLOAD_DIR.mkdir(parents=True, exist_ok=True)
        
        # Save file content
        with open(file_path, "wb") as f:
            content = await file.read()
            f.write(content)
        
        # Convert to absolute path for RAG system
        absolute_file_path = str(file_path.absolute())
        
        # Verify file exists and is readable
        if not file_path.exists():
            raise HTTPException(
                status_code=500,
                detail=f"File was not saved correctly: {file_path}"
            )
        
        # Ingest into RAG system with absolute path
        print(f"Attempting to ingest file: {absolute_file_path}")
        print(f"File exists: {file_path.exists()}")
        print(f"File size: {file_path.stat().st_size if file_path.exists() else 'N/A'} bytes")
        
        result = rag_wrapper.ingest_file(absolute_file_path)
        
        print(f"Ingestion result: {result}")
        
        if result.get("success"):
            return JSONResponse({
                "success": True,
                "message": f"File '{file.filename}' ingested successfully",
                "file_id": result.get("file_id"),
                "modality": result.get("modality"),
                "stats": result.get("graph_stats", {})
            })
        else:
            error_msg = result.get('error', 'Unknown error')
            print(f"Ingestion failed: {error_msg}")
            raise HTTPException(
                status_code=500,
                detail=f"Ingestion failed: {error_msg}"
            )
    except HTTPException:
        raise
    except Exception as e:
        import traceback
        error_trace = traceback.format_exc()
        print(f"Error processing file: {str(e)}")
        print(f"Traceback: {error_trace}")
        raise HTTPException(
            status_code=500,
            detail=f"Error processing file: {str(e)}"
        )


@router.post("/query")
async def rag_query(query: dict):
    """
    Query the RAG system directly (for testing/debugging)
    """
    if not rag_wrapper or not rag_wrapper.is_available():
        return JSONResponse({
            "answer": "RAG system is not available. Please check if Neo4j and Qdrant services are running.",
            "sources": [],
            "error": "RAG system not available"
        })
    
    query_text = query.get("query", "")
    if not query_text:
        return JSONResponse({
            "answer": "Please provide a query text.",
            "sources": [],
            "error": "Query text is required"
        })
    
    try:
        result = rag_wrapper.query(query_text)
        
        # Ensure we always return a proper structure
        if not result.get("answer"):
            if result.get("error"):
                result["answer"] = f"I encountered an error: {result['error']}. Please check the backend logs for details."
            else:
                result["answer"] = "I couldn't find relevant information to answer your query. Try rephrasing or upload more documents."
        
        return JSONResponse(result)
    except Exception as e:
        import traceback
        error_trace = traceback.format_exc()
        print(f"RAG query error: {e}")
        print(f"Traceback: {error_trace}")
        return JSONResponse({
            "answer": f"I encountered an error processing your query: {str(e)}. Please check the backend logs.",
            "sources": [],
            "error": str(e)
        })

