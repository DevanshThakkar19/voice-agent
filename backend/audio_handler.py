"""
Audio Handler - Manages audio capture and playback
Uses free, cross-platform audio libraries
"""

import numpy as np
import sounddevice as sd
from typing import Optional, Callable
import io


class AudioHandler:
    """Handles audio input/output operations"""
    
    def __init__(self, sample_rate: int = 16000, chunk_size: int = 4096):
        """
        Initialize audio handler
        
        Args:
            sample_rate: Audio sample rate (Hz)
            chunk_size: Number of samples per chunk
        """
        self.sample_rate = sample_rate
        self.chunk_size = chunk_size
        self.is_recording = False
        self.audio_stream = None
        
    def list_input_devices(self):
        """List all available audio input devices"""
        devices = sd.query_devices()
        input_devices = [d for d in devices if d['max_input_channels'] > 0]
        return input_devices
    
    def bytes_to_audio(self, audio_bytes: bytes) -> np.ndarray:
        """Convert bytes to numpy audio array"""
        # Assume 16-bit PCM audio
        audio_array = np.frombuffer(audio_bytes, dtype=np.int16)
        # Normalize to float32 [-1.0, 1.0]
        audio_array = audio_array.astype(np.float32) / 32768.0
        return audio_array
    
    def audio_to_bytes(self, audio_array: np.ndarray) -> bytes:
        """Convert numpy audio array to bytes"""
        # Convert float32 [-1.0, 1.0] to int16
        audio_array = (audio_array * 32767).astype(np.int16)
        return audio_array.tobytes()
    
    def play_audio(self, audio_data: np.ndarray, blocking: bool = True):
        """
        Play audio data
        
        Args:
            audio_data: Audio array (numpy array)
            blocking: Whether to block until playback completes
        """
        try:
            sd.play(audio_data, samplerate=self.sample_rate, blocking=blocking)
        except Exception as e:
            print(f"Error playing audio: {e}")
    
    def play_audio_bytes(self, audio_bytes: bytes, blocking: bool = True):
        """Play audio from bytes"""
        audio_array = self.bytes_to_audio(audio_bytes)
        self.play_audio(audio_array, blocking)
    
    def record_audio(self, duration: float) -> np.ndarray:
        """
        Record audio for specified duration
        
        Args:
            duration: Recording duration in seconds
            
        Returns:
            Audio array (numpy array)
        """
        try:
            recording = sd.rec(
                int(duration * self.sample_rate),
                samplerate=self.sample_rate,
                channels=1,
                dtype=np.float32
            )
            sd.wait()  # Wait until recording is finished
            return recording.flatten()
        except Exception as e:
            print(f"Error recording audio: {e}")
            return np.array([])
    
    def detect_voice_activity(self, audio_chunk: np.ndarray, threshold: float = 0.01) -> bool:
        """
        Simple voice activity detection based on energy
        
        Args:
            audio_chunk: Audio data chunk
            threshold: Energy threshold for voice detection
            
        Returns:
            True if voice activity detected
        """
        energy = np.mean(np.abs(audio_chunk))
        return energy > threshold
    
    def normalize_audio(self, audio_array: np.ndarray) -> np.ndarray:
        """Normalize audio to prevent clipping"""
        max_val = np.max(np.abs(audio_array))
        if max_val > 0:
            return audio_array / max_val * 0.95  # Leave some headroom
        return audio_array








