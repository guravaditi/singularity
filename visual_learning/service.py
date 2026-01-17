from .config import Config, logger
from .ai import ContentProcessor
from .audio import AudioGenerator
from .avatar import AvatarGenerator
from .agents import VisualLearningAgent, ExecutionMode, VisualConfigResponse

# Initialize Singleton Services
# Using module-level singletons for simplicity in this functional-style service
try:
    _ai_processor = ContentProcessor()
    _audio_generator = AudioGenerator()
    _avatar_generator = AvatarGenerator()
    _agent = VisualLearningAgent()
    logger.info("Service: All subsystems initialized.")
except Exception as e:
    logger.critical(f"Service: Failed to initialize subsystems: {e}")
    raise

def process_visual_learning(input_text: str, language: str = "en", visual_mode: str = "visual") -> VisualConfigResponse:
    """
    Main Orchestrator public API.
    
    Args:
        input_text (str): The technical content to be processed.
        language (str): ISO language code (default 'en').
        visual_mode (str): Requested mode ('standard', 'audio', 'visual').

    Returns:
        VisualConfigResponse: Typed dictionary with results and URLs.
    """
    logger.info(f"Service: Processing Request [len={len(input_text)} chars, lang={language}, mode={visual_mode}]")
    
    # 1. Routing
    mode = _agent.determine_flow(visual_mode)
    
    # 2. AI Processing
    # We always process text first as it is the foundation
    logger.info("Service: Step 1/3 - Text Simplification")
    content_data = _ai_processor.simplify_content(input_text, language)
    
    simplified_text = content_data.get("simplified_text", "")
    if not simplified_text:
        logger.error("Service: No simplified text produced. Aborting media generation.")
        return _agent.format_response(content_data)

    if mode == ExecutionMode.STANDARD:
        return _agent.format_response(content_data)

    # 3. Audio Generation
    logger.info("Service: Step 2/3 - Audio Generation")
    audio_path = None
    try:
        audio_path = _audio_generator.generate_speech(simplified_text)
    except Exception as e:
        logger.error(f"Service: Unexpected error in audio generation: {e}")
        # Continue execution, just without audio
        
    if mode == ExecutionMode.AUDIO_ONLY:
        return _agent.format_response(content_data, audio_path=audio_path)

    # 4. Avatar Generation
    logger.info("Service: Step 3/3 - Avatar Generation")
    video_url = None
    
    # Only attempt avatar if we have a valid key (basic check handled in class, but double check logic here)
    if Config.DID_API_KEY:
        try:
            # We pass audio_path only if we can serve it (here we can't serve local file to remote API easily without a tunnel)
            # So we pass None to force Text-to-Video mode on D-ID side, or we accept the design limitation.
            # Updated: agents.py documentation noted using text-driven fallback.
            video_url = _avatar_generator.create_talk(simplified_text, audio_url=None)
        except Exception as e:
            logger.error(f"Service: Unexpected error in avatar generation: {e}")
            video_url = Config.DEFAULT_AVATAR_IMAGE # Fallback to image
    else:
        video_url = Config.DEFAULT_AVATAR_IMAGE

    logger.info("Service: Request Completed.")
    return _agent.format_response(content_data, audio_path=audio_path, video_url=video_url)
