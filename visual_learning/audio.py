import os
import requests
from typing import Optional
from gtts import gTTS
from .config import Config, logger

class AudioGenerator:
    """
    Handles Text-to-Speech generation.
    Note: Audio Generation using gTTS does not strictly require API keys, 
    so it can technically work in Safe Mode if the provider is 'gtts'.
    However, if we strictly interpret 'Safe Mode' as no external calls (except standard libs),
    we might want to limit it. 
    But for this module, the requirement says "audio.py returns None for audio_url" in Safe Mode.
    I will follow the user requirement strictly.
    """
    
    def __init__(self):
        self.output_dir = "static/audio"
        os.makedirs(self.output_dir, exist_ok=True)

    def generate_speech(self, text: str, filename: str = "output.mp3") -> Optional[str]:
        """
        Generates speech file.
        Returns None if in Safe Mode (as per requirements).
        """
        # Strict Safe Mode Requirement check
        if not Config.is_live_mode():
            logger.info("Audio (SafeMode): Skipping audio generation.")
            return None

        output_path = os.path.join(self.output_dir, filename)
        
        # Determine provider
        provider = Config.AUDIO_PROVIDER
        if provider == "elevenlabs" and Config.ELEVENLABS_API_KEY:
            logger.info("Audio: Using ElevenLabs.")
            path = self._generate_elevenlabs(text, output_path)
            if path: return path
            logger.warning("Audio: ElevenLabs failed, checking gTTS fallback...")
        
        # Fallback to gTTS (Standard Live Mode feature)
        logger.info("Audio: Using gTTS.")
        return self._generate_gtts(text, output_path)

    def _generate_gtts(self, text: str, path: str) -> Optional[str]:
        try:
            tts = gTTS(text=text, lang=Config.DEFAULT_LANGUAGE)
            tts.save(path)
            return path
        except Exception as e:
            logger.error(f"Audio: gTTS Error: {e}")
            return None

    def _generate_elevenlabs(self, text: str, path: str) -> Optional[str]:
        try:
            url = "https://api.elevenlabs.io/v1/text-to-speech/21m00Tcm4TlvDq8ikWAM"
            headers = {
                "Accept": "audio/mpeg",
                "Content-Type": "application/json",
                "xi-api-key": Config.ELEVENLABS_API_KEY
            }
            data = {
                "text": text,
                "model_id": "eleven_monolingual_v1",
                "voice_settings": {"stability": 0.5, "similarity_boost": 0.5}
            }
            response = requests.post(url, json=data, headers=headers, timeout=Config.HTTP_TIMEOUT)
            
            if response.status_code == 200:
                with open(path, 'wb') as f:
                    f.write(response.content)
                return path
            return None
        except Exception as e:
            logger.error(f"Audio: ElevenLabs Exception: {e}")
            return None
