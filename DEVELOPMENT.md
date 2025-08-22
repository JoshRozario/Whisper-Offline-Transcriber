# Whisper Transcriber Development Setup

## Development Environment

1. Clone or download this repository
2. Create virtual environment:
   ```bash
   python -m venv .venv
   .venv\Scripts\activate  # Windows
   source .venv/bin/activate  # macOS/Linux
   ```

3. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```

4. Install FFmpeg (required for audio extraction)

## Development Dependencies

For development, you might want additional packages:

```bash
pip install black flake8 mypy  # Code formatting and linting
```

## Project Structure

- `main.py` - Application entry point
- `src/` - Main application package
  - `gui.py` - PySide6 GUI components
  - `worker.py` - Background processing thread
  - `transcriber.py` - Whisper backend abstractions
  - `utils.py` - Utility functions (FFmpeg, format conversion)

## Building Distribution

For creating a standalone executable, you can use PyInstaller:

```bash
pip install pyinstaller
pyinstaller --windowed --onefile main.py
```

## Code Style

- Use Black for code formatting: `black .`
- Use flake8 for linting: `flake8 src/`
- Use mypy for type checking: `mypy src/`

## Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Test thoroughly
5. Submit a pull request

## Testing

The application should be tested with:
- Various audio/video formats
- Different model sizes
- Both transcription backends
- Error conditions (missing FFmpeg, invalid files, etc.)
