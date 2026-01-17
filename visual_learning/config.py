import os
import logging
import sys
from typing import Optional
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

class Config:
    """
    Centralized configuration management for the Visual Learning Engine.
    Handles environment variables, logging setup, and default constants.
    """
    
    # --- API Keys ---
    GEMINI_API_KEY: Optional[str] = os.getenv("GEMINI_API_KEY")
    DID_API_KEY: Optional[str] = os.getenv("DID_API_KEY")
    ELEVENLABS_API_KEY: Optional[str] = os.getenv("ELEVENLABS_API_KEY")

    # --- Settings ---
    AUDIO_PROVIDER: str = os.getenv("AUDIO_PROVIDER", "gtts").lower()
    LOG_LEVEL: str = os.getenv("LOG_LEVEL", "INFO").upper()
    
    # --- Timeouts & Retries ---
    DID_POLL_TIMEOUT: int = 60  # seconds
    DID_POLL_INTERVAL: int = 2  # seconds
    HTTP_TIMEOUT: int = 10      # seconds for general API calls

    # --- Defaults ---
    DEFAULT_AVATAR_IMAGE: str = "https://img.freepik.com/free-psd/3d-illustration-person-with-sunglasses_23-2149436188.jpg"
    DEFAULT_LANGUAGE: str = "en"
    
    # --- Prompts ---
    SIMPLIFICATION_PROMPT: str = """
    You are an expert teacher. Simplify the following technical content into clear, student-friendly language.
    Format your response as a valid JSON object (no markdown formatting) with the following structure:
    {{
        "simplified_text": "The main explanation...",
        "key_points": ["Point 1", "Point 2", "Point 3"],
        "tone": "encouraging"
    }}
    
    Target Language: {language}
    Content: {text}
    """

    @classmethod
    def configure_logging(cls) -> logging.Logger:
        """
        Configures and returns a centralized logger.
        """
        logger = logging.getLogger("VisualLearningEngine")
        
        if not logger.handlers:
            handler = logging.StreamHandler(sys.stdout)
            formatter = logging.Formatter(
                '%(asctime)s - %(name)s - %(levelname)s - %(message)s'
            )
            handler.setFormatter(formatter)
            logger.addHandler(handler)
            
        logger.setLevel(getattr(logging, cls.LOG_LEVEL, logging.INFO))
        return logger

    @classmethod
    def is_live_mode(cls) -> bool:
        """
        Determines if the system is in LIVE_MODE.
        LIVE_MODE requires GEMINI_API_KEY and DID_API_KEY to be present.
        """
        return bool(cls.GEMINI_API_KEY and cls.DID_API_KEY)

    @classmethod
    def validate(cls) -> None:
        """
        Validates configuration and logs the active mode.
        """
        logger = cls.configure_logging()
        
        if cls.is_live_mode():
            logger.info("SYSTEM STARTUP: LIVE_MODE ACTIVE (All keys present).")
        else:
            logger.warning("SYSTEM STARTUP: SAFE_MODE ACTIVE (Missing keys).")
            if not cls.GEMINI_API_KEY:
                logger.warning(" - Missing: GEMINI_API_KEY")
            if not cls.DID_API_KEY:
                logger.warning(" - Missing: DID_API_KEY")
        
        if cls.AUDIO_PROVIDER == "elevenlabs" and not cls.ELEVENLABS_API_KEY:
            logger.warning("Config: ELEVENLABS_API_KEY missing but provider set to 'elevenlabs'. Will fallback to gTTS.")

# Initialize Logger globally for easy import
logger = Config.configure_logging()
