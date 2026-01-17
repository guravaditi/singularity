from enum import Enum
from typing import Dict, Any, Optional, TypedDict
from .config import logger

class ExecutionMode(Enum):
    STANDARD = "standard"   # Text Simplification Only
    VISUAL = "visual"       # Text + Audio + Avatar
    AUDIO_ONLY = "audio"    # Text + Audio

class VisualConfigResponse(TypedDict):
    """Schema for the public API response."""
    text: str
    key_points: list[str]
    audio_url: Optional[str]
    avatar_video_url: Optional[str]
    meta: Dict[str, Any]

class VisualLearningAgent:
    """
    Intelligent router for determining execution flow and formatting responses.
    """
    
    def determine_flow(self, request_mode: str) -> ExecutionMode:
        """
        Parses the user request mode string into a strongly typed ExecutionMode.
        defaults to STANDARD if unrecognized.
        """
        mode_str = (request_mode or "").lower().strip()
        
        if "visual" in mode_str or "avatar" in mode_str:
            logger.info("Agent: Selected Mode -> VISUAL")
            return ExecutionMode.VISUAL
        elif "audio" in mode_str:
            logger.info("Agent: Selected Mode -> AUDIO_ONLY")
            return ExecutionMode.AUDIO_ONLY
        else:
            logger.info("Agent: Selected Mode -> STANDARD")
            return ExecutionMode.STANDARD

    def format_response(self, 
                        content_data: Dict[str, Any], 
                        audio_path: Optional[str] = None, 
                        video_url: Optional[str] = None) -> VisualConfigResponse:
        """
        Formats the internal data into the standard public API response.
        """
        # Ensure data presence
        text_content = content_data.get("simplified_text", "")
        if not text_content and "text" in content_data: # Handle cases where key might differ
             text_content = content_data["text"]

        response: VisualConfigResponse = {
            "text": text_content,
            "key_points": content_data.get("key_points", []),
            "audio_url": audio_path,
            "avatar_video_url": video_url,
            "meta": {
                "tone": content_data.get("tone", "neutral"),
                "generated_at": "now" # In real app, put timestamp
            }
        }
        
        logger.debug(f"Agent: Response formatted. Video present: {bool(video_url)}")
        return response
