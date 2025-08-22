"""
Worker thread for background transcription processing.
"""

import os
import shutil
import tempfile
from typing import List
from PySide6.QtCore import QObject, Signal, QThread

from .utils import which_ffmpeg, extract_audio, segments_to_srt, segments_to_vtt
from .transcriber import Transcriber


class TranscribeWorker(QObject):
    progress = Signal(int)
    status = Signal(str)
    file_done = Signal(str, str, list)  # input_path, full_text, segments (as dicts)
    error = Signal(str)
    finished = Signal()

    def __init__(self, files: List[str], settings: dict):
        super().__init__()
        self.files = files
        self.settings = settings

    def run(self):
        ffmpeg_bin = which_ffmpeg()
        if not ffmpeg_bin:
            self.error.emit("FFmpeg not found on PATH. Please install FFmpeg and try again.")
            self.finished.emit()
            return

        backend = self.settings["backend"]
        model = self.settings["model"]
        language = self.settings["language"]
        out_dir = self.settings["output_dir"]
        use_gpu = self.settings["use_gpu"]
        save_txt = self.settings["save_txt"]
        save_srt = self.settings["save_srt"]
        save_vtt = self.settings["save_vtt"]

        def log(msg: str):
            self.status.emit(msg)

        # Prepare transcriber (load model once)
        try:
            transcriber = Transcriber(backend=backend, model_size=model, language=language,
                                      use_gpu=use_gpu, log_callback=log)
        except Exception as e:
            self.error.emit(str(e))
            self.finished.emit()
            return

        tmpdir = tempfile.mkdtemp(prefix="whisper_pyside_")
        try:
            n = len(self.files)
            for idx, path in enumerate(self.files, start=1):
                self.progress.emit(int((idx - 1) * 100 / n))
                log(f"[{idx}/{n}] Processing: {path}")
                base = os.path.splitext(os.path.basename(path))[0]

                # Extract audio
                wav_path = os.path.join(tmpdir, f"{base}.wav")
                try:
                    log("Extracting audio with FFmpeg...")
                    extract_audio(ffmpeg_bin, path, wav_path)
                except Exception as e:
                    self.error.emit(f"Audio extraction failed for '{path}': {e}")
                    continue

                # Transcribe
                try:
                    full_text, segs = transcriber.transcribe(wav_path)
                except Exception as e:
                    self.error.emit(f"Transcription failed for '{path}': {e}")
                    continue

                # Save outputs
                out_text = full_text if full_text else ""
                seg_dicts = [dict(start=s.start, end=s.end, text=s.text) for s in segs]

                if not os.path.isdir(out_dir):
                    try:
                        os.makedirs(out_dir, exist_ok=True)
                    except Exception as e:
                        self.error.emit(f"Cannot create output dir '{out_dir}': {e}")
                        continue

                if save_txt:
                    txt_path = os.path.join(out_dir, base + ".txt")
                    with open(txt_path, "w", encoding="utf-8") as f:
                        f.write(out_text + ("\n" if not out_text.endswith("\n") else ""))
                    log(f"Saved TXT: {txt_path}")

                if save_srt and segs:
                    srt_path = os.path.join(out_dir, base + ".srt")
                    with open(srt_path, "w", encoding="utf-8") as f:
                        f.write(segments_to_srt(segs))
                    log(f"Saved SRT: {srt_path}")

                if save_vtt and segs:
                    vtt_path = os.path.join(out_dir, base + ".vtt")
                    with open(vtt_path, "w", encoding="utf-8") as f:
                        f.write(segments_to_vtt(segs))
                    log(f"Saved VTT: {vtt_path}")

                # Emit file done
                self.file_done.emit(path, out_text, seg_dicts)

                self.progress.emit(int(idx * 100 / n))

        finally:
            try:
                shutil.rmtree(tmpdir, ignore_errors=True)
            except Exception:
                pass
            self.finished.emit()
