import os
import time
from visual_learning.service import process_visual_learning
from visual_learning.config import Config

# Mock content about Machine Learning
INPUT_TEXT = """
Machine learning (ML) is a field of study in artificial intelligence concerned with the development and study of statistical algorithms that can learn from data and generalize to unseen data, and thus perform tasks without explicit instructions. Recently, artificial neural networks have been able to surpass many previous approaches in performance.
"""

def print_separator(char="="):
    print(char * 60)

def validate_response(data: dict):
    """Basic schema validation to ensure API contract is met."""
    required_keys = ["text", "key_points", "audio_url", "avatar_video_url", "meta"]
    missing = [k for k in required_keys if k not in data]
    
    if missing:
        print(f"[X] FAIL: Response missing keys: {missing}")
    else:
        print("[/] PASS: Response schema valid.")
        
    if data["avatar_video_url"] == Config.DEFAULT_AVATAR_IMAGE:
        print("[!] WARN: Avatar fallback image was used.")
    elif data["avatar_video_url"]:
         print("[*] INFO: Live Avatar Video URL generated.")

def run_demo():
    print_separator()
    print("   VISUAL LEARNING ENGINE - PRODUCTION DEMO RUN    ")
    print_separator()

    # Pre-flight checks
    print("Configuration Check:")
    print(f" - Gemini Key:   {'[OK]' if Config.GEMINI_API_KEY else '[MISSING] (Mock Mode)'}")
    print(f" - D-ID Key:     {'[OK]' if Config.DID_API_KEY else '[MISSING] (Static Fallback)'}")
    print(f" - Audio Prov:   {Config.AUDIO_PROVIDER.upper()}")
    print_separator("-")
    
    start_time = time.time()
    
    try:
        print("\nProcessing Request...\n")
        result = process_visual_learning(
            input_text=INPUT_TEXT,
            language="en",
            visual_mode="visual"
        )
        
        elapsed = time.time() - start_time
        
        print_separator()
        print(f"COMPLETED in {elapsed:.2f} seconds")
        print_separator()
        
        # Validation
        validate_response(result)
        
        print("\nOUTPUTS:")
        print(f" > Simplified: {result['text'][:100]}...")
        print(f" > Key Points: {len(result['key_points'])} points")
        print(f" > Audio:      {result['audio_url']}")
        print(f" > Video:      {result['avatar_video_url']}")
        
    except Exception as e:
        print(f"\n[X] CRITICAL ERROR during execution: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    run_demo()
