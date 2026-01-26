import os
from pathlib import Path
from app.runners.base import Runner
from app.models import TTSRequest, TTSResult
from app.runners.build_cmd import build_vieneu_command

class VieNeuRunner(Runner):
    def __init__(self):
        self.python_path = os.getenv("VIENEU_PYTHON_PATH", "/home/lamquy/Project/TTS/VieNeu-TTS/.venv/bin/python")
        self.script_path = os.getenv("VIENEU_SCRIPT_PATH", "/home/lamquy/Project/TTS/VieNeu-TTS/main.py")

    def run(self, job_id: str, req: TTSRequest) -> TTSResult:
        job_dir, wav_path, meta_path = self._prepare_job_dir(job_id)
        
        cmd = build_vieneu_command(
            python_path = self.python_path,
            script_path = self.script_path,
            input_text =  req.text,
            output_path = str(wav_path.absolute()),
            params = req.params
        )
        
        import time
        start_t = time.time()
        
        cwd = str(Path(self.script_path).parent)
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
                    "options": ['Binh', 'Tuyen', 'Vinh', 'Doan', 'Ly', 'Ngoc'], # Cần cập nhật đúng danh sách
                    "default": "Binh"
                },
                "backbone_repo": {
                    "type": "select", 
                    "options": [
                        "pnnbao-ump/VieNeu-TTS-0.3B", 
                        "pnnbao-ump/VieNeu-TTS",
                        "pnnbao-ump/VieNeu-TTS-q8-gguf",
                        "pnnbao-ump/VieNeu-TTS-q4-gguf",
                        "pnnbao-ump/VieNeu-TTS-0.3B-q4-gguf",
                        "pnnbao-ump/VieNeu-TTS-0.3B-q8-gguf"
                    ],
                    "default": "pnnbao-ump/VieNeu-TTS-0.3B"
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
                "use_vinorm": {
                    "type": "bool", 
                    "default": False
                }
                
            }
        }
