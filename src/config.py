"""
Configuration settings for the Whisper Transcriber application.
"""

import os

# Application settings
APP_NAME = "Whisper Transcriber"
APP_VERSION = "1.0.0"

# Default settings
DEFAULT_BACKEND = "faster-whisper"
DEFAULT_MODEL = "small"
DEFAULT_LANGUAGE = "auto"
DEFAULT_OUTPUT_DIR = os.path.join(os.path.expanduser("~"), "WhisperTranscripts")

# Supported file extensions
AUDIO_EXTENSIONS = [".wav", ".mp3", ".m4a", ".flac", ".ogg", ".aac", ".wma"]
VIDEO_EXTENSIONS = [".mp4", ".mov", ".mkv", ".avi", ".webm"]
SUPPORTED_EXTENSIONS = AUDIO_EXTENSIONS + VIDEO_EXTENSIONS

# Whisper models available
WHISPER_MODELS = ["tiny", "base", "small", "medium", "large-v3"]

# Supported languages (subset - Whisper supports many more)
LANGUAGES = [
    ("auto", "Auto-detect"),
    ("en", "English"),
    ("fr", "French"),
    ("de", "German"),
    ("es", "Spanish"),
    ("it", "Italian"),
    ("pt", "Portuguese"),
    ("ru", "Russian"),
    ("zh", "Chinese"),
    ("ja", "Japanese"),
    ("ko", "Korean"),
]

# UI settings
WINDOW_MIN_WIDTH = 900
WINDOW_MIN_HEIGHT = 600
