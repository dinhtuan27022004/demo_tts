import math, json
from pathlib import Path
from app.runners.base import Runner
from app.models import TTSRequest, TTSResult
from app.runners.build_cmd import build_vieneu_command

import subprocess
ARTIFACT_DIR = Path("artifacts")

class VietTTSRunner(Runner):
    def __init__(self):
        self.python_path = "/home/lamquy/Project/TTS/VieNeu-TTS/.venv/bin/python"
        self.script_path ="/home/lamquy/Project/TTS/VieNeu-TTS/main.py"

    def run(self, job_id: str, req: TTSRequest) -> TTSResult:
        job_dir = ARTIFACT_DIR / job_id
        job_dir.mkdir(parents=True, exist_ok=True)

        wav_path = job_dir / "output.wav"
        meta_path = job_dir / "meta.json"
        
        cmd = build_vieneu_command(
            python_path = self.python_path,
            script_path = self.script_path,
            input_text =  req.text,
            output_path = wav_path,
            temperature = req.params.get("temperature", 1.0),
            preset_voice = req.params.get("preset_voice", "Binh"),
            sample_audio_path = req.params.get("sample_audio_path"),
            sample_text = req.params.get("sample_text"),
        )
        print(cmd)
        process = subprocess.Popen(
            cmd
        )

        print("helo")
        for line in process.stdout:
            print(line, end="")   # in ra terminal
            # bạn có thể:
            # log_store.append(job_id, line)
            # update progress

        code = process.wait()
        print("Exit code:", code)


        with meta_path.open("w") as f:
            json.dump({"model": req.model, "sr": sr}, f)

        return TTSResult(
            audio_path=str(wav_path),
            meta_path=str(meta_path),
        )
