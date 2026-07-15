"""
Voice Agent - Main FastAPI Server
Handles WebSocket connections for real-time voice communication
"""

from fastapi import FastAPI, WebSocket, WebSocketDisconnect
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from fastapi.middleware.cors import CORSMiddleware
import uvicorn
import json
import asyncio
from typing import List

from audio_handler import AudioHandler
from stt_engine import STTEngine
from llm_engine import LLMEngine
from tts_engine import TTSEngine
from conversation import ConversationManager

# Try to include RAG API (optional)
try:
    from rag_api import router as rag_router
    RAG_ROUTES_AVAILABLE = True
except Exception as e:
    RAG_ROUTES_AVAILABLE = False
    print(f"RAG routes not available (optional feature): {e}")

app = FastAPI(title="Voice Agent API")

# Include RAG routes if available
if RAG_ROUTES_AVAILABLE:
    try:
        app.include_router(rag_router)
        print("✅ RAG API routes enabled")
    except Exception as e:
        print(f"⚠️ Could not enable RAG routes: {e}")

# CORS middleware for frontend
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # In production, specify your frontend URL
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Initialize components
audio_handler = AudioHandler()
stt_engine = STTEngine()
llm_engine = LLMEngine()
tts_engine = TTSEngine(engine_type="gtts")  # Using gTTS for better quality
conversation_manager = ConversationManager()

# Active WebSocket connections
active_connections: List[WebSocket] = []


@app.get("/")
async def read_root():
    """Health check"""
    return {"status": "Voice Agent API is running", "service": "voice-agent"}


@app.websocket("/ws")
async def websocket_endpoint(websocket: WebSocket):
    """Main WebSocket endpoint for real-time voice communication"""
    await websocket.accept()
    active_connections.append(websocket)
    
    try:
        # Send initial connection message
        await websocket.send_json({
            "type": "connected",
            "message": "Voice agent ready!"
        })
        
        while True:
            # Receive data from frontend (can be JSON or bytes)
            try:
                data = await websocket.receive()
                
                if "bytes" in data:
                    # Audio data received
                    audio_data = data["bytes"]
                    await process_voice_interaction(websocket, audio_data)
                elif "text" in data:
                    # Text command (e.g., reset, clear history)
                    text_data = json.loads(data["text"])
                    await handle_text_command(websocket, text_data)
                    
            except Exception as e:
                print(f"Error receiving data: {e}")
                break
            
    except WebSocketDisconnect:
        active_connections.remove(websocket)
    except Exception as e:
        print(f"WebSocket error: {e}")
        try:
            await websocket.send_json({
                "type": "error",
                "message": str(e)
            })
        except:
            pass
    finally:
        if websocket in active_connections:
            active_connections.remove(websocket)


async def handle_text_command(websocket: WebSocket, command: dict):
    """Handle text commands from frontend"""
    cmd = command.get("command")
    
    if cmd == "clear_history":
        conversation_manager.clear_history()
        await websocket.send_json({
            "type": "history_cleared",
            "message": "Conversation history cleared"
        })
    elif cmd == "get_stats":
        stats = conversation_manager.get_session_stats()
        await websocket.send_json({
            "type": "stats",
            "stats": stats
        })
    elif cmd == "export_conversation":
        # Export conversation as JSON
        history = conversation_manager.get_full_history()
        await websocket.send_json({
            "type": "conversation_export",
            "history": history,
            "format": "json"
        })
    elif cmd == "export_txt":
        # Export conversation as plain text
        history = conversation_manager.get_full_history()
        txt_content = "\n\n".join([
            f"{'👤 You' if msg['role'] == 'user' else '🤖 Agent'}: {msg['content']}"
            for msg in history
        ])
        await websocket.send_json({
            "type": "conversation_export",
            "content": txt_content,
            "format": "txt"
        })


async def process_voice_interaction(websocket: WebSocket, audio_data: bytes):
    """Process complete voice interaction pipeline"""
    try:
        # 1. Send processing status
        await websocket.send_json({
            "type": "status",
            "status": "listening",
            "message": "Processing your voice..."
        })
        
        # 2. Speech-to-Text
        user_text = await stt_engine.transcribe(audio_data)
        
        if not user_text or len(user_text.strip()) == 0:
            await websocket.send_json({
                "type": "status",
                "status": "error",
                "message": "Could not understand audio. Please try again."
            })
            return
        
        # Send transcribed text
        await websocket.send_json({
            "type": "transcription",
            "text": user_text
        })
        
        # 3. Add to conversation history
        conversation_manager.add_user_message(user_text)
        
        # 4. Get LLM response (streaming)
        await websocket.send_json({
            "type": "status",
            "status": "thinking",
            "message": "Agent is thinking..."
        })
        
        # Stream response in real-time
        agent_response = ""
        await websocket.send_json({
            "type": "response_start",
            "message": "Agent is responding..."
        })
        
        async for chunk in llm_engine.generate_response_stream(
            conversation_manager.get_conversation_history()
        ):
            agent_response += chunk
            # Send each chunk to frontend
            await websocket.send_json({
                "type": "response_chunk",
                "chunk": chunk,
                "partial": agent_response
            })
        
        # 5. Add complete agent response to history
        agent_response = agent_response.strip()
        if agent_response:
            conversation_manager.add_agent_message(agent_response)
            
            # 6. Text-to-Speech
            await websocket.send_json({
                "type": "status",
                "status": "speaking",
                "message": "Agent is speaking..."
            })
            
            audio_response = await tts_engine.synthesize(agent_response)
            
            # Send audio response as base64 for easier handling
            import base64
            audio_base64 = base64.b64encode(audio_response).decode('utf-8')
            audio_data_url = f"data:audio/wav;base64,{audio_base64}"
            
            # Send complete response with audio (single message)
            await websocket.send_json({
                "type": "response_complete",
                "text": agent_response,
                "audio": audio_data_url
            })
        
        # Send ready status
        await websocket.send_json({
            "type": "status",
            "status": "ready",
            "message": "Ready for next input"
        })
        
    except Exception as e:
        print(f"Error processing voice interaction: {e}")
        import traceback
        traceback.print_exc()
        await websocket.send_json({
            "type": "error",
            "message": f"Error: {str(e)}"
        })


@app.get("/health")
async def health_check():
    """Health check endpoint"""
    return {"status": "healthy", "service": "voice-agent"}


if __name__ == "__main__":
    uvicorn.run(
        "main:app",
        host="0.0.0.0",
        port=8000,
        reload=True,
        log_level="info"
    )

