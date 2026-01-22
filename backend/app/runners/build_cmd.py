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
) -> list[str]:
    """Build command for VieNeu-TTS model."""
    cmd = [
        python_path,
        script_path,
        "--text", input_text,
        "--temperature", str(temperature),
        "--preset_voice", preset_voice,
        "--output", output_path,
    ]
    
    if sample_audio_path and sample_text and os.path.exists(sample_audio_path):
        cmd.extend(["--sample_audio", sample_audio_path])
        cmd.extend(["--sample_text", sample_text])
    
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
    voice = sample_audio_path if (voice_cloning and sample_audio_path) else preset_voice
    
    return [
        python_path,
        script_path,
        "--text", input_text,
        "--speed", str(speed),
        "--output", output_path,
        "--voice", voice,
    ]


# def build_piper_command(
#     config: ModelConfig,
#     input_text: str,
#     output_path: str,
#     speed: float,
# ) -> list[str]:
#     """Build command for Piper TTS model."""
#     return [
#         config.python_path,
#         config.script_path,
#         "--text", input_text,
#         "--speed", str(speed),
#         "--output", output_path,
#     ]