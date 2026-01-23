import math, json
from pathlib import Path
from app.runners.base import Runner
from app.models import TTSRequest, TTSResult
from app.runners.build_cmd import build_piper_command

import subprocess
ARTIFACT_DIR = Path("artifacts")

class PiperRunner(Runner):
    def __init__(self):
        self.python_path = "/home/lamquy/miniconda3/bin/python"
        self.script_path ="/home/lamquy/Project/TTS/Piper/main.py"

    def run(self, job_id: str, req: TTSRequest) -> TTSResult:
        job_dir = ARTIFACT_DIR / job_id
        job_dir.mkdir(parents=True, exist_ok=True)

        wav_path = job_dir / "output.wav"
        meta_path = job_dir / "meta.json"
        
  
        preset_voice = req.params.get("preset_voice") or "vi_VN-vais1000-medium"
        
        cmd = build_piper_command(
            python_path = self.python_path,
            script_path = self.script_path,
            input_text =  req.text,
            preset_voice = preset_voice,
            output_path = str(wav_path.absolute()),
            speed = req.params.get("speed"),
            noise_scale = req.params.get("noise_scale"),
            noise_w = req.params.get("noise_w"),
            sentence_silence = req.params.get("sentence_silence"),
            speaker = req.params.get("speaker"),
        )
        print(f"Executing command: {' '.join(cmd)}")
        cwd = str(Path(self.script_path).parent)
        process = subprocess.Popen(
            cmd,
            stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT,
            text=True,
            cwd=cwd
        )

        for line in process.stdout:
            print(line, end="")

        code = process.wait()
        print("Exit code:", code)

        with meta_path.open("w") as f:
            json.dump({
                "model": req.model, 
                "text": req.text,
                "preset_voice": req.params.get("preset_voice"),
                "speed": req.params.get("speed"),
                "noise_scale": req.params.get("noise_scale"),
                "noise_w": req.params.get("noise_w"),
                "sentence_silence": req.params.get("sentence_silence"),
            }
            , f)

        return TTSResult(
            audio_path=str(wav_path),
            meta_path=str(meta_path),
        )

    def get_config(self) -> dict:
        return {
            "parameters": {
                "speed": {
                    "type": "float", 
                    "default": 1.0, 
                    "min": 0.5, 
                    "max": 2.0
                },
                "preset_voice": {
                    "type": "select",
                    "options": [
                        "vi_VN-25hours_single-low",
                        "vi_VN-vais1000-medium",
                        "vi_VN-vivos-x_low"
                    ],
                    "default": "vi_VN-vais1000-medium"
                },
                "noise_scale": {
                    "type": "float",
                    "default": 0.667,
                    "min": 0.0,
                    "max": 1.0
                },
                "noise_w": {
                    "type": "float",
                    "default": 0.8,
                    "min": 0.0,
                    "max": 1.0
                },
                "sentence_silence": {
                    "type": "float",
                    "default": 0.2,
                    "min": 0.0,
                    "max": 3.0
                },
            }
        }
