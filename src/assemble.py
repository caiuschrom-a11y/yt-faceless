"""Assemble script + voice + B-roll into a YouTube-ready MP4.

Uses ffmpeg via subprocess. Operator must have ffmpeg on PATH.

The voice generation step is wired to ElevenLabs by default. For local
voice, swap in Coqui-TTS or Piper.

B-roll: defaults to looping a Pexels stock clip (operator brings the
mp4). v1 will pull tag-matched clips automatically.
"""

from __future__ import annotations

import subprocess
from dataclasses import dataclass
from pathlib import Path


@dataclass
class AssemblyConfig:
    voice_audio_path: Path
    broll_video_path: Path | None
    background_music_path: Path | None = None
    fade_in_s: float = 0.5
    fade_out_s: float = 0.5
    bg_music_volume_db: float = -22.0


def assemble(*, voice_path: Path, broll_path: Path | None,
             bg_music_path: Path | None, out_path: Path) -> Path:
    """ffmpeg pipeline: stretch broll to voice length, mix audio, encode H.264."""
    out_path.parent.mkdir(parents=True, exist_ok=True)

    inputs: list[str] = ["-i", str(voice_path)]
    if broll_path:
        inputs += ["-stream_loop", "-1", "-i", str(broll_path)]
    if bg_music_path:
        inputs += ["-i", str(bg_music_path)]

    # Audio mix: voice + bg_music (ducked)
    if bg_music_path:
        filter_complex = (
            "[2:a]volume=0.15[bg];"
            "[0:a][bg]amix=inputs=2:duration=first:dropout_transition=0[aout]"
        )
        audio_map = ["-map", "[aout]"]
    else:
        filter_complex = ""
        audio_map = ["-map", "0:a"]

    if broll_path:
        video_map = ["-map", "1:v:0"]
    else:
        video_map = []

    cmd = ["ffmpeg", "-y", *inputs]
    if filter_complex:
        cmd += ["-filter_complex", filter_complex]
    cmd += [
        "-shortest",
        *video_map, *audio_map,
        "-c:v", "libx264", "-preset", "medium", "-crf", "22",
        "-c:a", "aac", "-b:a", "192k",
        "-pix_fmt", "yuv420p",
        str(out_path),
    ]
    subprocess.run(cmd, check=True)
    return out_path
