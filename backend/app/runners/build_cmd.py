import os

def build_vieneu_command(
    python_path: str,
    script_path: str,
    input_text: str,
    output_path: str,
    params: dict
) -> list[str]:
    """Build command for VieNeu-TTS model."""
    cmd = [
        str(python_path),
        str(script_path),
        "--text", str(input_text),
        "--temperature", str(params.get("temperature", 1.0)),
        "--top_k", str(params.get("top_k", 50)),
        "--speed", str(params.get("speed", 1.0)),
        "--output", str(output_path)
    ]
    
    if params.get("backbone_repo"):
        cmd.extend(["--backbone_repo", str(params["backbone_repo"])])
    if params.get("codec_repo"):
        cmd.extend(["--codec_repo", str(params["codec_repo"])])
    
    sample_audio_path = params.get("sample_audio_path")
    sample_text = params.get("sample_text")
    if sample_audio_path and sample_text and os.path.exists(sample_audio_path):
        cmd.extend(["--sample_audio", str(sample_audio_path)])
        cmd.extend(["--sample_text", str(sample_text)])
    else:
        cmd.extend(["--preset_voice", str(params.get("preset_voice") or "Binh")])
    return cmd


def build_viettts_command(
    python_path: str,
    script_path: str,
    input_text: str,
    output_path: str,
    params: dict
) -> list[str]:
    """Build command for Viet-TTS model."""
    sample_audio_path = params.get("sample_audio_path")
    preset_voice = params.get("preset_voice", "0")
    voice = str(sample_audio_path) if sample_audio_path else str(preset_voice if preset_voice else "0")
    
    return [
        str(python_path),
        str(script_path),
        "--text", str(input_text),
        "--speed", str(params.get("speed", 1.0)),
        "--output", str(output_path),
        "--voice", voice,
    ]


def build_piper_command(
    python_path: str,
    script_path: str,
    piper_bin_path: str,
    input_text: str,
    output_path: str,
    params: dict
) -> list[str]:
    """Build command for Piper TTS model."""
    # Split output_path into directory and filename for main.py
    output_dir = os.path.dirname(output_path)
    output_filename = os.path.basename(output_path)
    
    # Get model name and ensure it ends with .onnx if it's just a preset name
    model = params.get("preset_voice", "vi_VN-vais1000-medium")
    if not model.endswith(".onnx") and "/" not in model and "\\" not in model:
        model = f"{model}.onnx"
    
    # If model is just a filename, it's expected to be in the 'model' subfolder 
    # of the script's directory (Piper/model/)
    if "/" not in model and "\\" not in model:
        model = os.path.join("model", model)

    # Convert speed to length_scale (Piper: < 1.0 is faster, > 1.0 is slower)
    speed = float(params.get("speed", 1.0))
    length_scale = 1.0 / speed if speed > 0 else 1.0

    cmd = [
        str(python_path),
        str(script_path),
        "--piper_cli", str(piper_bin_path),
        "--text", input_text,
        "--output_dir", output_dir,
        "--output_filename", output_filename,
        "--model", model,
        "--length_scale", str(length_scale),
        "--noise_scale", str(params.get("noise_scale", 0.667)),
        "--noise_w", str(params.get("noise_w", 0.8)),
        "--sentence_silence", str(params.get("sentence_silence", 0.2)),
        "--volume", str(params.get("volume", 1.0)),
    ]
    
    if params.get("no_normalize"):
        cmd.append("--no-normalize")
        
    return cmd


def build_f5_command(
    cli_path: str,
    input_text: str,
    output_dir: str,
    output_file: str,
    params: dict
) -> list[str]:
    """Build command for F5-TTS model."""
    cmd = [
        str(cli_path),
        "--model", "F5TTS_Base",
        "--ref_audio", str(params.get("ref_audio_path")),
        "--ref_text", params.get("ref_text", "cả hai bên hãy cố gắng hiểu cho nhau"),
        "--gen_text", input_text,
        "--speed", str(params.get("speed", 1.0)),
        "--vocoder_name", "vocos",
        "--output_dir", str(output_dir),
        "--output_file", output_file
    ]

    if params.get("vocab_file"):
        cmd.extend(["--vocab_file", params["vocab_file"]])
    if params.get("ckpt_file"):
        cmd.extend(["--ckpt_file", params["ckpt_file"]])

    return cmd

def build_xtts_command(
    python_path: str,
    script_path: str,
    input_text: str,
    output_path: str,
    params: dict
) -> list[str]:
    """Build command for XTTSv2 model."""
    return [
        str(python_path),
        str(script_path),
        "--text", input_text,
        "--ref_audio", str(params.get("ref_audio_path")),
        "--output_file", str(output_path)
    ]
