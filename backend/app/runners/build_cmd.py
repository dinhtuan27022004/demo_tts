import os
import subprocess
import threading
from dataclasses import dataclass
from typing import Callable, Optional

def build_vieneu_command(
    python_path: str,
    script_path: str,
    input_text: str,
    output_path: str,
    temperature: float,
    preset_voice: str,
    sample_audio_path: Optional[str],
    sample_text: str,
    top_k: int,
    speed: float = 1.0,
    backbone_repo: str = None,
    codec_repo: str = None
) -> list[str]:
    """Build command for VieNeu-TTS model."""
    cmd = [
        str(python_path),
        str(script_path),
        "--text", str(input_text),
        "--temperature", str(temperature),
        "--top_k", str(top_k),
        "--speed", str(speed),
        "--preset_voice", str(preset_voice if preset_voice else "Binh"),
        "--output", str(output_path)
    ]

    if backbone_repo:
        cmd.extend(["--backbone_repo", str(backbone_repo)])
    if codec_repo:
        cmd.extend(["--codec_repo", str(codec_repo)])
    
    if sample_audio_path and sample_text and os.path.exists(sample_audio_path):
        cmd.extend(["--sample_audio", str(sample_audio_path)])
        cmd.extend(["--sample_text", str(sample_text)])
    
    return cmd


def build_viettts_command(
    python_path: str,
    script_path: str,
    input_text: str,
    output_path: str,
    speed: float,
    preset_voice: str,
    sample_audio_path: Optional[str],
) -> list[str]:
    """Build command for Viet-TTS model."""
    voice = str(sample_audio_path) if sample_audio_path else str(preset_voice if preset_voice else "0")
    
    return [
        str(python_path),
        str(script_path),
        "--text", str(input_text),
        "--speed", str(speed),
        "--output", str(output_path),
        "--voice", voice,
    ]


def build_piper_command(
    python_path: str,
    script_path: str,
    input_text: str,
    output_path: str,
    preset_voice: str,
    speed: float = 1.0,
    noise_scale: float = 0.667,
    noise_w: float = 0.8,
    sentence_silence: float = 0.2,
    speaker: Optional[int] = None,
) -> list[str]:
    """Build command for Piper TTS model."""
    cmd = [
        python_path,
        script_path,
        "--text", input_text,
        "--output", output_path,
        "--model", preset_voice,
        "--speed", str(speed),
        "--noise_scale", str(noise_scale),
        "--noise_w", str(noise_w),
        "--sentence_silence", str(sentence_silence),
    ]
    if speaker is not None:
        cmd.extend(["--speaker", str(speaker)])
    return cmd