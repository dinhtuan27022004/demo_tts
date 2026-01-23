import math, json
from pathlib import Path
from app.runners.base import Runner
from app.models import TTSRequest, TTSResult
from app.runners.build_cmd import build_viettts_command

import subprocess
ARTIFACT_DIR = Path("artifacts")

class VietTTSRunner(Runner):
    def __init__(self):
        self.python_path = "/home/lamquy/miniconda3/envs/viettts/bin/python"
        self.script_path ="/home/lamquy/Project/TTS/viet-tts/main.py"

    def run(self, job_id: str, req: TTSRequest) -> TTSResult:
        job_dir = ARTIFACT_DIR / job_id
        job_dir.mkdir(parents=True, exist_ok=True)

        wav_path = job_dir / "output.wav"
        meta_path = job_dir / "meta.json"
        
        cmd = build_viettts_command(
            python_path = self.python_path,
            script_path = self.script_path,
            input_text =  req.text,
            output_path = str(wav_path.absolute()),
            speed = req.params.get("speed", 1.0),
            preset_voice = req.params.get("preset_voice", "0"),
            sample_audio_path = str(Path(req.params["sample_audio_path"]).absolute()) if req.params.get("sample_audio_path") else None,
            sample_text = req.params.get("sample_text", None),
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
            print(line, end="")   # in ra terminal
        code = process.wait()
        print("Exit code:", code)


    
        with meta_path.open("w") as f:
            json.dump({
                "model": req.model,
                "text": req.text,
                "preset_voice": req.params.get("preset_voice", "0"),
                "speed": req.params.get("speed", 1.0),
                "sample_audio_path": req.params.get("sample_audio_path", None),
                "sample_text": req.params.get("sample_text", None),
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
                    "options": ["0", "1", "2", "3", "4"],
                    "default": "0"
                },
                "sample_audio_path": {
                    "type": "file", 
                    "optional": True
                },
                "sample_text": {
                    "type": "string", 
                    "optional": True
                }
            }
        }
