# Whisper Transcriber (PySide6)  Offline Video/Audio  Text/SRT/VTT

A lightweight desktop app to turn **video or audio** into **text, SRT, or VTT** subtitles **fully offline** using OpenAI Whisper engines.

## Why this?

- Private, offline transcription  no data leaves your machine.
- Works with both **faster-whisper** (CPU-friendly, fast) and **openai-whisper**

---

## Quick Start

1) **Install FFmpeg** and ensure it's on your `PATH`:
- **Windows**: Install from https://www.gyan.dev/ffmpeg/builds/ then add `/bin` to PATH.
- **macOS**: `brew install ffmpeg`
- **Linux**: `sudo apt-get install ffmpeg` (Debian/Ubuntu) or your distro equivalent.

2) **Create a virtual environment (recommended)**:
```bash
python -m venv .venv
# Windows
.venv\Scripts\activate
# macOS/Linux
source .venv/bin/activate
```

3) **Install dependencies**:
```bash
pip install -r requirements.txt
```

4) **Run the application**:
```bash
python main.py
```

---

## Features

### Input Support
- **Audio formats**: WAV, MP3, M4A, FLAC, OGG, AAC, WMA
- **Video formats**: MP4, MOV, MKV, AVI, WebM
- **Drag & drop** or file picker support
- **Batch processing** of multiple files

### Transcription Backends
- **faster-whisper** (default): CTranslate2-based, faster and more memory efficient
- **openai-whisper**: Original PyTorch implementation

### Output Formats
- **TXT**: Plain text transcription
- **SRT**: SubRip subtitle format with timestamps
- **VTT**: WebVTT subtitle format

### Models Available
- `tiny`: Fastest, least accurate (~39 MB)
- `base`: Good balance (~74 MB)
- `small`: Better accuracy (~244 MB) - **default**
- `medium`: High accuracy (~769 MB)
- `large-v3`: Best accuracy (~1550 MB)

### Language Support
- Auto-detection (default)
- Manual selection: English, French, German, Spanish, Italian, Portuguese, Russian, Chinese, Japanese, Korean, and more

---

## Application Structure

```
transcriber/
 main.py              # Entry point
 requirements.txt     # Dependencies
 README.md           # This file
 src/
     __init__.py     # Package initialization
     gui.py          # Main GUI window
     worker.py       # Background processing thread
     transcriber.py  # Whisper backend implementations
     utils.py        # Utility functions (FFmpeg, format conversion)
```

---

## Usage

1. **Start the application**: `python main.py`
2. **Add files**: Click "Add Files" or drag & drop audio/video files
3. **Configure settings**:
   - Choose backend (faster-whisper recommended)
   - Select model size (small is a good default)
   - Set language (auto-detect works well)
   - Choose output folder
   - Select output formats (TXT/SRT/VTT)
4. **Click "Transcribe"** and wait for processing to complete

---

## Requirements

### System Requirements
- **Python 3.9+**
- **FFmpeg** installed and accessible via PATH
- **4GB+ RAM** recommended (depends on model size)

### Python Dependencies
- `PySide6>=6.5.0` - GUI framework
- `faster-whisper>=0.10.0` - Fast Whisper implementation (default)

**OR** (alternative):
- `openai-whisper>=20231117` - Original Whisper implementation
- `torch>=2.0.0` - Required for openai-whisper

---

## Performance Tips

### For CPU-only machines:
- Use **faster-whisper** backend
- Choose **small** or **base** model
- The app will automatically use `int8` computation for better CPU performance

### For GPU machines:
- Check "Use GPU" in settings
- Ensure you have CUDA-compatible versions of the libraries
- **faster-whisper** requires CTranslate2 with CUDA support
- **openai-whisper** requires PyTorch with CUDA support

---

## Troubleshooting

### "FFmpeg not found"
- Install FFmpeg from official sources
- Ensure ffmpeg.exe is in your system PATH
- Test by running `ffmpeg -version` in terminal

### "faster-whisper not installed"
- Run: `pip install faster-whisper`
- Or switch to openai-whisper backend

### "openai-whisper not installed"
- Run: `pip install openai-whisper torch`
- Or switch to faster-whisper backend

### Out of memory errors
- Use a smaller model (tiny/base instead of large)
- Process files one at a time
- Close other applications to free RAM

---

## Model Download

The first time you use a model size, it will be downloaded automatically:
- Models are cached locally
- Subsequent uses are fully offline
- Download sizes range from ~39MB (tiny) to ~1.5GB (large-v3)
