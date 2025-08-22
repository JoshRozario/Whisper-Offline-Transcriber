"""
Utility functions for audio extraction and format conversion.
"""

import os
import shutil
import subprocess
from typing import Optional, List
from dataclasses import dataclass


@dataclass
class Segment:
    start: float
    end: float
    text: str


def which_ffmpeg() -> Optional[str]:
    """Return path to ffmpeg binary or None if not found."""
    return shutil.which("ffmpeg")


def extract_audio(ffmpeg_path: str, src: str, dst_wav: str) -> None:
    """
    Extract mono 16kHz WAV with ffmpeg. Raises RuntimeError on failure.
    """
    cmd = [
        ffmpeg_path,
        "-y",
        "-i", src,
        "-vn",
        "-ac", "1",
        "-ar", "16000",
        "-f", "wav",
        dst_wav
    ]
    proc = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
    if proc.returncode != 0:
        raise RuntimeError(f"FFmpeg failed:\n{proc.stderr}")


def fmt_ts(seconds: float) -> str:
    """
    Format seconds as SRT timestamp: HH:MM:SS,mmm
    """
    if seconds is None:
        seconds = 0.0
    ms = int(round(seconds * 1000))
    hh = ms // 3_600_000
    ms -= hh * 3_600_000
    mm = ms // 60_000
    ms -= mm * 60_000
    ss = ms // 1000
    ms -= ss * 1000
    return f"{hh:02d}:{mm:02d}:{ss:02d},{ms:03d}"


def fmt_ts_vtt(seconds: float) -> str:
    """
    Format seconds as VTT timestamp: HH:MM:SS.mmm
    """
    if seconds is None:
        seconds = 0.0
    ms = int(round(seconds * 1000))
    hh = ms // 3_600_000
    ms -= hh * 3_600_000
    mm = ms // 60_000
    ms -= mm * 60_000
    ss = ms // 1000
    ms -= ss * 1000
    return f"{hh:02d}:{mm:02d}:{ss:02d}.{ms:03d}"


def segments_to_srt(segments: List[Segment]) -> str:
    """Convert segments to SRT format."""
    lines = []
    for i, seg in enumerate(segments, start=1):
        lines.append(str(i))
        lines.append(f"{fmt_ts(seg.start)} --> {fmt_ts(seg.end)}")
        lines.append(seg.text.strip())
        lines.append("")  # blank line
    return "\n".join(lines).strip() + "\n"


def segments_to_vtt(segments: List[Segment]) -> str:
    """Convert segments to VTT format."""
    lines = ["WEBVTT", ""]
    for seg in segments:
        lines.append(f"{fmt_ts_vtt(seg.start)} --> {fmt_ts_vtt(seg.end)}")
        lines.append(seg.text.strip())
        lines.append("")
    return "\n".join(lines).strip() + "\n"
