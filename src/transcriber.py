"""
Transcriber backends for faster-whisper and openai-whisper.
"""

from typing import List, Optional, Tuple, Callable
from .utils import Segment


class Transcriber:
    """
    Wrapper that chooses either faster-whisper or openai-whisper.
    """
    def __init__(self, backend: str, model_size: str, language: Optional[str],
                 use_gpu: bool, log_callback: Callable[[str], None]):
        self.backend = backend
        self.model_size = model_size
        self.language = language if language and language.lower() != "auto" else None
        self.use_gpu = use_gpu
        self.log = log_callback
        self.impl = None

        if backend == "faster-whisper":
            self._init_faster_whisper()
        elif backend == "openai-whisper":
            self._init_openai_whisper()
        else:
            raise ValueError("Unknown backend")

    def _init_faster_whisper(self):
        try:
            from faster_whisper import WhisperModel
        except Exception as e:
            raise RuntimeError("faster-whisper not installed. Install it or choose openai-whisper.") from e

        device = "cuda" if self.use_gpu else "cpu"
        compute_type = "float16" if self.use_gpu else "int8"
        self.log(f"Loading faster-whisper model '{self.model_size}' on {device} ({compute_type})...")
        self.impl = WhisperModel(self.model_size, device=device, compute_type=compute_type)

    def _init_openai_whisper(self):
        try:
            import whisper  # type: ignore
            import torch  # ensure torch exists for clearer error
            _ = torch.__version__
        except Exception as e:
            raise RuntimeError("openai-whisper (and torch) not installed. Install them or choose faster-whisper.") from e

        self.log(f"Loading openai-whisper model '{self.model_size}'...")
        import whisper
        # fp16 only if GPU
        self.impl = whisper.load_model(self.model_size, device="cuda" if self.use_gpu else "cpu")

    def transcribe(self, wav_path: str) -> Tuple[str, List[Segment]]:
        """
        Returns (full_text, segments)
        """
        if self.backend == "faster-whisper":
            return self._transcribe_fw(wav_path)
        else:
            return self._transcribe_ow(wav_path)

    def _transcribe_fw(self, wav_path: str) -> Tuple[str, List[Segment]]:
        from faster_whisper import WhisperModel  # type: ignore
        assert self.impl is not None and isinstance(self.impl, WhisperModel)

        self.log("Transcribing (faster-whisper)...")
        segments, info = self.impl.transcribe(
            wav_path,
            language=self.language,
            vad_filter=True,
            vad_parameters=dict(min_silence_duration_ms=500),
            beam_size=5
        )
        segs: List[Segment] = []
        full_text = []
        for seg in segments:
            segs.append(Segment(start=seg.start or 0.0, end=seg.end or 0.0, text=seg.text or ""))
            full_text.append(seg.text or "")
        return (" ".join(full_text).strip(), segs)

    def _transcribe_ow(self, wav_path: str) -> Tuple[str, List[Segment]]:
        import whisper  # type: ignore
        self.log("Transcribing (openai-whisper)...")
        result = self.impl.transcribe(
            wav_path,
            language=self.language,
            task="transcribe",
            fp16=self.use_gpu
        )
        segs: List[Segment] = []
        full_text = result.get("text", "").strip()
        for seg in result.get("segments", []):
            segs.append(Segment(start=float(seg.get("start", 0.0)),
                                end=float(seg.get("end", 0.0)),
                                text=str(seg.get("text", ""))))
        return (full_text, segs)
