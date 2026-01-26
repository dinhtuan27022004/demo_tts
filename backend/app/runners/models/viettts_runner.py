import math, json, os
from pathlib import Path
from app.runners.base import Runner
from app.models import TTSRequest, TTSResult
from app.runners.build_cmd import build_viettts_command


class VietTTSRunner(Runner):
    def __init__(self):
        self.python_path = os.getenv("VIETTTS_PYTHON_PATH", "/home/lamquy/miniconda3/envs/viettts/bin/python")
        self.script_path = os.getenv("VIETTTS_SCRIPT_PATH", "/home/lamquy/Project/TTS/viet-tts/main.py")

    def run(self, job_id: str, req: TTSRequest) -> TTSResult:
        job_dir, wav_path, meta_path = self._prepare_job_dir(job_id)
        
        cmd = build_viettts_command(
            python_path = self.python_path,
            script_path = self.script_path,
            input_text =  req.text,
            output_path = str(wav_path.absolute()),
            params = req.params
        )
        
        import time
        start_t = time.time()
        self._run_subprocess(cmd, cwd=cwd)
        runtime = time.time() - start_t

        self._save_metadata(meta_path, {
            "model": req.model,
            "text": req.text,
            "runtime": runtime,
            **req.params
        })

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
                    "options": ["0", "1", "2", "3", "4", "5", "6", "7", "8"],
                    "default": "0"
                },
                "sample_audio_path": {
                    "type": "file", 
                    "optional": True
                },
                "sample_text": {
                    "type": "string", 
                    "optional": True
                },
                "use_vinorm": {
                    "type": "bool", 
                    "default": False
                }
            }
        }
