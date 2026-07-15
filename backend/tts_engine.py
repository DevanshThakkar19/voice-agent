"""
Text-to-Speech Engine
Uses free services: pyttsx3 (local, completely free) or gTTS (Google, free)
"""

import pyttsx3
from gtts import gTTS
import io
import os
from typing import Optional, Union
import tempfile
import numpy as np


class TTSEngine:
    """Text-to-Speech engine using free services"""
    
    def __init__(self, engine_type: str = "gtts", language: str = "en", voice_speed: float = 1.0):
        """
        Initialize TTS engine
        
        Args:
            engine_type: "pyttsx3" (local, free) or "gtts" (Google, free, requires internet)
            language: Language code (e.g., "en" for English)
            voice_speed: Speech rate multiplier (0.5 = slow, 1.0 = normal, 1.5 = fast)
        """
        self.engine_type = engine_type
        self.language = language
        self.voice_speed = voice_speed
        self.engine = None
        
        if engine_type == "pyttsx3":
            self._init_pyttsx3()
        elif engine_type == "gtts":
            print("Using Google TTS (requires internet)")
        else:
            raise ValueError(f"Unknown engine type: {engine_type}")
    
    def _init_pyttsx3(self):
        """Initialize pyttsx3 engine"""
        try:
            self.engine = pyttsx3.init()
            
            # Configure voice settings
            voices = self.engine.getProperty('voices')
            if voices:
                # Try to find a female voice, fallback to first available
                for voice in voices:
                    if 'female' in voice.name.lower() or 'zira' in voice.name.lower():
                        self.engine.setProperty('voice', voice.id)
                        break
                else:
                    self.engine.setProperty('voice', voices[0].id)
            
            # Set speech rate (words per minute)
            self.engine.setProperty('rate', int(150 * self.voice_speed))
            
            # Set volume (0.0 to 1.0)
            self.engine.setProperty('volume', 0.9)
            
            print("pyttsx3 engine initialized successfully!")
        except Exception as e:
            print(f"Error initializing pyttsx3: {e}")
            print("Falling back to gTTS...")
            self.engine_type = "gtts"
    
    async def synthesize(
        self,
        text: str,
        output_format: str = "wav",
        slow: bool = False
    ) -> Union[bytes, str]:
        """
        Synthesize speech from text
        
        Args:
            text: Text to convert to speech
            output_format: Output format ("wav" or "mp3")
            slow: For gTTS, whether to speak slowly
            
        Returns:
            Audio data as bytes (WAV format)
        """
        if self.engine_type == "pyttsx3":
            return await self._synthesize_pyttsx3(text)
        elif self.engine_type == "gtts":
            return await self._synthesize_gtts(text, output_format, slow)
        else:
            raise ValueError(f"Unknown engine type: {self.engine_type}")
    
    async def _synthesize_pyttsx3(self, text: str) -> bytes:
        """Synthesize using pyttsx3"""
        try:
            # Create temporary file
            with tempfile.NamedTemporaryFile(delete=False, suffix=".wav") as tmp_file:
                tmp_path = tmp_file.name
            
            # Save to file
            self.engine.save_to_file(text, tmp_path)
            self.engine.runAndWait()
            
            # Read file as bytes
            with open(tmp_path, "rb") as f:
                audio_data = f.read()
            
            # Clean up
            os.unlink(tmp_path)
            
            return audio_data
        except Exception as e:
            print(f"pyttsx3 synthesis error: {e}")
            # Fallback to gTTS
            return await self._synthesize_gtts(text)
    
    async def _synthesize_gtts(self, text: str, output_format: str = "mp3", slow: bool = False) -> bytes:
        """Synthesize using Google TTS"""
        try:
            # Adjust speed - gTTS doesn't support speed directly, but we can use slow parameter
            # For faster speech, we'd need to post-process, but for now just use normal speed
            tts = gTTS(text=text, lang=self.language, slow=slow)
            
            # Save to bytes buffer
            audio_buffer = io.BytesIO()
            tts.write_to_fp(audio_buffer)
            audio_buffer.seek(0)
            
            audio_data = audio_buffer.read()
            return audio_data
        except Exception as e:
            print(f"gTTS synthesis error: {e}")
            # Return empty audio as fallback
            return b""
    
    def set_voice_rate(self, rate: int):
        """Set speech rate (words per minute) - only for pyttsx3"""
        if self.engine_type == "pyttsx3" and self.engine:
            self.engine.setProperty('rate', rate)
    
    def set_volume(self, volume: float):
        """Set volume (0.0 to 1.0) - only for pyttsx3"""
        if self.engine_type == "pyttsx3" and self.engine:
            self.engine.setProperty('volume', max(0.0, min(1.0, volume)))
    
    def set_speed(self, speed: float):
        """Set voice speed multiplier (0.5 = slow, 1.0 = normal, 1.5 = fast)"""
        self.voice_speed = speed
        if self.engine_type == "pyttsx3" and self.engine:
            self.engine.setProperty('rate', int(150 * speed))
