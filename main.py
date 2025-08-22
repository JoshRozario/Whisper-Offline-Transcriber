#!/usr/bin/env python3
"""
Whisper Transcriber (PySide6)  Offline video/audio to text/SRT/VTT

Features:
- Accepts audio/video files (via file picker or drag-and-drop).
- Extracts audio with FFmpeg into 16kHz mono WAV.
- Transcribes offline using either:
    - faster-whisper (CTranslate2)  -> faster and lighter on CPU; good default
    - openai-whisper (PyTorch)      -> original reference implementation
- Saves .txt, .srt, and .vtt transcripts.
- Simple GUI with model size, backend, language (auto/manual), and output folder.

Requirements:
- Python 3.9+
- FFmpeg installed and on PATH
- PySide6
- EITHER faster-whisper OR openai-whisper (+ torch) installed

Run:
    pip install -r requirements.txt
    python main.py

Notes:
- First time you use a model, it will download weights locally (offline afterwards).
- For best CPU performance, use faster-whisper with compute_type="int8" or "int8_float16".
- For GPU (if available), set "Use GPU" in the UI (faster-whisper requires proper CUDA build).
"""

import sys
import os

# Add src to path for imports
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))

from src.gui import main

if __name__ == "__main__":
    main()
