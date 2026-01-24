import math, json
from pathlib import Path
from app.runners.base import Runner
from app.models import TTSRequest, TTSResult
from app.runners.build_cmd import build_vieneu_command

import subprocess
ARTIFACT_DIR = Path("artifacts")

class VieNeuRunner(Runner):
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
            output_path = str(wav_path.absolute()),
            temperature = req.params.get("temperature", 1.0),
            preset_voice = req.params.get("preset_voice", "Binh"),
            sample_audio_path = str(Path(req.params["sample_audio_path"]).absolute()) if req.params.get("sample_audio_path") else None,
            sample_text = req.params.get("sample_text", ""),
            top_k = req.params.get("top_k", 50),
            speed = req.params.get("speed", 1.0),
            backbone_repo = req.params.get("backbone_repo"),
            codec_repo = req.params.get("codec_repo"),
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

        print("helo")
        for line in process.stdout:
            print(line, end="")   # in ra terminal

        code = process.wait()
        print("Exit code:", code)
        
        with meta_path.open("w") as f:
            json.dump({
                "model": req.model, 
                "text": req.text,
                "preset_voice": req.params.get("preset_voice", "None"),
                "sample_audio_path": req.params.get("sample_audio_path", "None"),
                "sample_text": req.params.get("sample_text", "None"),
                "temperature": req.params.get("temperature", 1.0),
                "top_k": req.params.get("top_k", 50),
                "speed": req.params.get("speed", 1.0),
                "max_chars": req.params.get("max_chars", 256),
                "backbone_repo": req.params.get("backbone_repo", "None"),
                "codec_repo": req.params.get("codec_repo", "None"),
                "max_batch_size": req.params.get("max_batch_size", 4),
            }
            , f)

        return TTSResult(
            audio_path=str(wav_path),
            meta_path=str(meta_path),
        )

    def get_config(self) -> dict:
        return {
            "parameters": {
                "preset_voice": {
                    "type": "select",
                    "options": ['Binh', 'Tuyen', 'Vinh', 'Doan', 'Ly', 'Ngoc'], # Cần cập nhật đúng danh sách
                    "default": "Binh"
                },
                "backbone_repo": {
                    "type": "select", 
                    "options": [
                        "pnnbao-ump/VieNeu-TTS",
                        "pnnbao-ump/VieNeu-TTS-0.3B", 
                        "pnnbao-ump/VieNeu-TTS-q8-gguf",
                        "pnnbao-ump/VieNeu-TTS-q4-gguf",
                        "pnnbao-ump/VieNeu-TTS-0.3B-q4-gguf",
                        "pnnbao-ump/VieNeu-TTS-0.3B-q8-gguf"
                    ],
                    "default": "pnnbao-ump/VieNeu-TTS"
                },
                "codec_repo": {
                    "type": "select",
                    "options": [
                        "neuphonic/distill-neucodec",
                        "neuphonic/neucodec",
                        "neuphonic/neucodec-onnx-decoder-int8"
                    ],
                    "default": "neuphonic/distill-neucodec"          
                },
                "temperature": {
                    "type": "float", 
                    "default": 1.0, 
                    "min": 0.1, 
                    "max": 2.0
                },
                "top_k": {
                    "type": "int", 
                    "default": 50, 
                    "min": 1, 
                    "max": 100
                },
                "speed": {
                    "type": "float", 
                    "default": 1.0, 
                    "min": 0.5, 
                    "max": 2.0
                },
                
                "sample_audio_path": {
                    "type": "file", 
                    "default": None
                },
                "sample_text": {
                    "type": "string", 
                    "default": None
                },
                
                
            }
        }
