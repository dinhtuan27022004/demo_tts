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
    seed: int,
) -> list[str]:
    """Build command for VieNeu-TTS model."""
    cmd = [
        str(python_path),
        str(script_path),
        "--text", str(input_text),
        "--temperature", str(temperature),
        "--top_k", str(top_k),
        "--seed", str(seed),
        "--preset_voice", str(preset_voice if preset_voice else "Binh"),
        "--output", str(output_path),
    ]
    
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
    speed: float,
) -> list[str]:
    """Build command for Piper TTS model."""
    return [
        python_path,
        script_path,
        "--text", input_text,
        "--speed", str(speed),
        "--output", output_path,
    ]