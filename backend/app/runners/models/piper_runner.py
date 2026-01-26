import math, json, os
from pathlib import Path
from app.runners.base import Runner
from app.models import TTSRequest, TTSResult
from app.runners.build_cmd import build_piper_command


class PiperRunner(Runner):
    def __init__(self):
        self.python_path = os.getenv("PIPER_PYTHON_PATH", "/home/lamquy/miniconda3/bin/python")
        self.script_path = os.getenv("PIPER_SCRIPT_PATH", "/home/lamquy/Project/TTS/Piper/main.py")
        self.piper_bin_path = os.getenv("PIPER_BIN_PATH", "/home/lamquy/miniconda3/bin/piper")

    def run(self, job_id: str, req: TTSRequest) -> TTSResult:
        job_dir, wav_path, meta_path = self._prepare_job_dir(job_id)
        
        # Convert Windows path to WSL path for the backend logic if needed
        # But since the runner executes in WSL, and _prepare_job_dir likely returns paths
        # that are mountable, we should ensure they are in /mnt/c format.
        
        # Assuming wav_path is already in a format compatible with WSL (e.g. /mnt/c/...)
        # if the whole backend is running in WSL.
        
        cmd = build_piper_command(
            python_path = self.python_path,
            script_path = self.script_path,
            piper_bin_path = self.piper_bin_path,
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
                "preset_voice": {
                    "type": "select",
                    "options": [
                        "vi_VN-25hours_single-low",
                        "vi_VN-vais1000-medium",
                        "vi_VN-vivos-x_low"
                    ],
                    "default": "vi_VN-vais1000-medium",
                    "label": "Giọng đọc"
                },
                "speed": {
                    "type": "float", 
                    "default": 1.0, 
                    "min": 0.5, 
                    "max": 2.0,
                    "label": "Tốc độ (length_scale)"
                },
                "noise_scale": {
                    "type": "float",
                    "default": 0.667,
                    "min": 0.0,
                    "max": 1.0,
                    "label": "Độ biến thiên (noise_scale)"
                },
                "noise_w": {
                    "type": "float",
                    "default": 0.8,
                    "min": 0.0,
                    "max": 1.0,
                    "label": "Độ rộng âm tiết (noise_w)"
                },
                "sentence_silence": {
                    "type": "float",
                    "default": 0.2,
                    "min": 0.0,
                    "max": 3.0,
                    "label": "Khoảng lặng câu"
                },
                "volume": {
                    "type": "float",
                    "default": 1.0,
                    "min": 0.0,
                    "max": 2.0,
                    "label": "Âm lượng"
                },
                "no_normalize": {
                    "type": "bool",
                    "default": False,
                    "label": "Không chuẩn hóa"
                },
                "use_vinorm": {
                    "type": "bool", 
                    "default": False
                }
            }
        }
