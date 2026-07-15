"""
Speech-to-Text Engine
Uses free services: OpenAI Whisper (local) or Whisper API (free tier)
"""

import whisper
import io
import numpy as np
from typing import Optional
import os
from dotenv import load_dotenv
from pathlib import Path

# Load .env from project root (parent directory of backend)
# override=True ensures .env file values take precedence over environment variables
env_path = Path(__file__).parent.parent / '.env'
load_dotenv(dotenv_path=env_path, override=True)


class STTEngine:
    """Speech-to-Text engine using Whisper"""
    
    def __init__(self, model_size: str = "base", use_api: bool = False):
        """
        Initialize STT engine
        
        Args:
            model_size: Whisper model size (tiny, base, small, medium, large)
                       Smaller = faster but less accurate
                       'tiny' or 'base' recommended for free/local
            use_api: If True, use OpenAI Whisper API (requires API key, free tier available)
                     If False, use local Whisper model (completely free, no API needed)
        """
        self.use_api = use_api
        self.model_size = model_size
        self.model = None
        self.client = None
        
        if use_api:
            # Use OpenAI API (free tier: 500 requests/day)
            try:
                from openai import OpenAI
                api_key = os.getenv("OPENAI_API_KEY")
                if not api_key:
                    print("Warning: OPENAI_API_KEY not found. Falling back to local model.")
                    self.use_api = False
                else:
                    self.client = OpenAI(api_key=api_key)
                    print("Using OpenAI Whisper API (free tier)")
            except ImportError:
                print("OpenAI library not installed. Using local Whisper.")
                self.use_api = False
        
        if not self.use_api:
            # Load local Whisper model (free, offline)
            print(f"Loading local Whisper model: {model_size}")
            try:
                self.model = whisper.load_model(model_size)
                print("Local Whisper model loaded successfully!")
            except Exception as e:
                print(f"Error loading Whisper model: {e}")
                print("Falling back to 'tiny' model...")
                try:
                    self.model = whisper.load_model("tiny")
                except Exception as e2:
                    print(f"Could not load Whisper model: {e2}")
                    print("Please install: pip install openai-whisper")
    
    async def transcribe(self, audio_data: bytes) -> Optional[str]:
        """
        Transcribe audio bytes to text
        
        Args:
            audio_data: Audio data as bytes (WAV format preferred)
            
        Returns:
            Transcribed text or None if error
        """
        try:
            if self.use_api:
                return await self._transcribe_api(audio_data)
            else:
                return await self._transcribe_local(audio_data)
        except Exception as e:
            print(f"STT error: {e}")
            return None
    
    async def _transcribe_api(self, audio_data: bytes) -> Optional[str]:
        """Transcribe using OpenAI Whisper API"""
        try:
            # Create a file-like object from bytes
            audio_file = io.BytesIO(audio_data)
            audio_file.name = "audio.webm"  # Support webm from browser
            
            # Call OpenAI Whisper API (supports webm, wav, mp3, etc.)
            transcript = self.client.audio.transcriptions.create(
                model="whisper-1",
                file=audio_file,
                language="en"  # Can be auto-detected if omitted
            )
            
            return transcript.text.strip()
        except Exception as e:
            print(f"API transcription error: {e}")
            import traceback
            traceback.print_exc()
            return None
    
    async def _transcribe_local(self, audio_data: bytes) -> Optional[str]:
        """Transcribe using local Whisper model"""
        if not self.model:
            print("Whisper model not loaded")
            return None
            
        try:
            # Whisper can handle various audio formats (webm, wav, mp3, etc.)
            # Save to temporary file and let Whisper handle format detection
            import tempfile
            import os
            
            # Create temp file with .webm extension (or let Whisper detect)
            with tempfile.NamedTemporaryFile(delete=False, suffix=".webm") as tmp_file:
                tmp_file.write(audio_data)
                tmp_path = tmp_file.name
            
            try:
                # Transcribe - Whisper handles format conversion internally
                result = self.model.transcribe(
                    tmp_path,
                    language="en",
                    fp16=False  # Use float32 for compatibility
                )
                return result["text"].strip()
            finally:
                # Clean up temp file
                try:
                    os.unlink(tmp_path)
                except:
                    pass
                    
        except Exception as e:
            print(f"Local transcription error: {e}")
            import traceback
            traceback.print_exc()
            return None
    
    def transcribe_file(self, audio_file_path: str) -> Optional[str]:
        """Transcribe audio from file (for testing)"""
        try:
            if self.use_api:
                with open(audio_file_path, "rb") as f:
                    audio_data = f.read()
                import asyncio
                return asyncio.run(self._transcribe_api(audio_data))
            else:
                if not self.model:
                    return None
                result = self.model.transcribe(audio_file_path, language="en")
                return result["text"].strip()
        except Exception as e:
            print(f"File transcription error: {e}")
            return None

