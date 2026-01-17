# Visual Learning Engine

A modular, production-grade AI teacher system that converts technical content into simplified text, audio, and 3D avatar videos.

## Features

- **Text Processing**: Simplifies complex topics using Google Gemini.
- **Audio Generation**: Converts text to natural speech using ElevenLabs or gTTS.
- **Avatar Creation**: Generates talking head videos using D-ID.
- **Smart Routing**: "Safe Mode" and "Live Mode" for robust development.

## Quick Start

### 1. Installation

```bash
pip install -r requirements.txt
```

### 2. Configuration & Activation

The system operates in **Safe Mode** (static fallbacks) by default. **Live Mode** (real AI/Avatar generation) activates automatically when valid API keys are detected.

**To Activate Live Mode:**

1.  Rename `.env.example` to `.env`.
2.  Populate the following variables:

```ini
# Required for Text Simplification
GEMINI_API_KEY=your_gemini_key

# Required for Avatar Video Generation
DID_API_KEY=your_did_key
```

### 3. Usage

**Programmatic:**
```python
from visual_learning.service import process_visual_learning

result = process_visual_learning(
    input_text="Explain Quantum Computing",
    visual_mode="visual"
)
```

**Verification:**
Run the test runner to verify mode and outputs:
```bash
python test_visual_engine.py
```

| Mode | Expected Output |
| :--- | :--- |
| **Safe Mode** | Static 3D Image URL |
| **Live Mode** | Generated MP4 Video URL |

## Architecture

- `config.py`: Central Logger & Safe/Live Mode detection.
- `agents.py`: Request routing and response formatting.
- `service.py`: Main orchestration logic.
- `ai.py` / `audio.py` / `avatar.py`: Core components.

## License
MIT
