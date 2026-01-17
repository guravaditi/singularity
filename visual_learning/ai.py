import json
from typing import Dict, List, Any
import google.generativeai as genai
from .config import Config, logger

class ContentProcessor:
    """
    Handles AI text processing using Google Gemini.
    Simplifies technical content into student-friendly language.
    """
    
    def __init__(self):
        self.model = None
        if Config.is_live_mode() and Config.GEMINI_API_KEY:
            try:
                genai.configure(api_key=Config.GEMINI_API_KEY)
                self.model = genai.GenerativeModel('gemini-pro')
                logger.info("AI: Gemini initialized in LIVE_MODE.")
            except Exception as e:
                logger.error(f"AI: Failed to initialize Gemini: {e}")
        else:
            logger.info("AI: System in SAFE_MODE. Using Mock AI.")

    def simplify_content(self, text: str, language: str = "en") -> Dict[str, Any]:
        """
        Simplifies technical text.
        Returns mock data if in Safe Mode or if API fails.
        """
        fallback_response = {
            "simplified_text": text,
            "key_points": ["Could not simplify content due to system unavailability."],
            "tone": "neutral"
        }

        # Explicit Safe Mode Check
        if not self.model or not Config.is_live_mode():
            logger.info("AI (SafeMode): Returning Passthrough/Mock content.")
            return {
                "simplified_text": "SAFE_MODE MOCK: " + text[:50] + "...",
                "key_points": ["SafeMode Point A", "SafeMode Point B"],
                "tone": "mock"
            }

        try:
            logger.debug(f"AI: Sending simplification request to Gemini ({language})")
            prompt = Config.SIMPLIFICATION_PROMPT.format(language=language, text=text)
            
            response = self.model.generate_content(prompt)
            
            # Robust JSON extraction
            content_str = response.text.replace("```json", "").replace("```", "").strip()
            data = json.loads(content_str)
            
            logger.info("AI: Simplification successful.")
            return data

        except json.JSONDecodeError as je:
            logger.error(f"AI: JSON Parse Error: {je}")
            return fallback_response
        except Exception as e:
            logger.error(f"AI: Gemini API error: {e}")
            return fallback_response
