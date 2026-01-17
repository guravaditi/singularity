import requests
import time
from typing import Optional
from .config import Config, logger

class AvatarGenerator:
    """
    Handles 3D Avatar Video Generation.
    SAFE_MODE: Returns static default image.
    LIVE_MODE: Calls D-ID API.
    """
    
    def __init__(self):
        self.api_key = Config.DID_API_KEY
        self.headers = {
            "Authorization": f"Basic {self.api_key}" if self.api_key else "",
            "Content-Type": "application/json"
        }

    def create_talk(self, text: str, audio_url: Optional[str] = None) -> str:
        """
        Creates a talking head video.
        """
        # Explicit Safe Mode Check
        if not Config.is_live_mode():
            logger.info("Avatar (SafeMode): Returning static fallback image.")
            return Config.DEFAULT_AVATAR_IMAGE

        if not self.api_key:
            logger.warning("Avatar: Live Mode active but Key missing? Fallback.")
            return Config.DEFAULT_AVATAR_IMAGE

        try:
            use_audio = audio_url and audio_url.startswith("http")
            payload = {
                "source_url": Config.DEFAULT_AVATAR_IMAGE,
                "script": {
                    "type": "audio" if use_audio else "text",
                    "input": audio_url if use_audio else text,
                },
                "config": {"fluent": True, "pad_audio": "0.0"}
            }
            
            if not use_audio:
                payload["script"]["provider"] = {
                    "type": "microsoft",
                    "voice_id": "en-US-JennyNeural"
                }

            logger.info("Avatar: Requesting creation from D-ID...")
            response = requests.post(
                "https://api.d-id.com/talks", 
                json=payload, 
                headers=self.headers,
                timeout=Config.HTTP_TIMEOUT
            )
            
            if response.status_code == 201:
                talk_id = response.json().get("id")
                return self._poll_status(talk_id)
            else:
                logger.error(f"Avatar: Creation failed ({response.status_code}).")
                return Config.DEFAULT_AVATAR_IMAGE

        except Exception as e:
            logger.error(f"Avatar: Exception: {e}")
            return Config.DEFAULT_AVATAR_IMAGE

    def _poll_status(self, talk_id: str) -> str:
        url = f"https://api.d-id.com/talks/{talk_id}"
        start_time = time.time()
        
        while (time.time() - start_time) < Config.DID_POLL_TIMEOUT:
            try:
                response = requests.get(url, headers=self.headers, timeout=Config.HTTP_TIMEOUT)
                if response.status_code == 200:
                    status = response.json().get("status")
                    if status == "done":
                        return response.json().get("result_url")
                    elif status == "error":
                        return Config.DEFAULT_AVATAR_IMAGE
                time.sleep(Config.DID_POLL_INTERVAL)
            except Exception:
                pass
                
        logger.error("Avatar: Polling Timeout.")
        return Config.DEFAULT_AVATAR_IMAGE
