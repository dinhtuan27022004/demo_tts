import os
from app.runners.base import Runner
from app.models import TTSRequest, TTSResult
from app.runners.build_cmd import build_xtts_command

class XTTSRunner(Runner):
    def __init__(self):
 
        # Gán đường dẫn từ Config
        self.venv_python = os.getenv("XTTS_PYTHON_PATH", "/home/lamquy/miniconda3/envs/xtts-finetune/bin/python")
        self.script_path = os.getenv("XTTS_SCRIPT_PATH", "/home/lamquy/Project/TTS/XTTSv2-Finetuning-for-New-Languages/run_xttsv2.py")
        
        # File giọng mẫu mặc định (Dùng khi user không upload)
        self.default_ref_audio = os.getenv("XTTS_DEFAULT_REF_AUDIO", "/home/lamquy/Project/TTS/F5-TTS-Vietnamese/samples/ref/ref.wav")

        # Kiểm tra an toàn lúc khởi động (In ra log để biết sai đường dẫn ngay)
        if not os.path.exists(self.venv_python):
            print(f"⚠️ [XTTS Warning] Không tìm thấy Python tại: {self.venv_python}")
        else:
            print(f"✅ [XTTS] Python path OK: {self.venv_python}")

        if not os.path.exists(self.script_path):
            print(f"⚠️ [XTTS Warning] Không tìm thấy Script tại: {self.script_path}")
        else:
            print(f"✅ [XTTS] Script path OK: {self.script_path}")

    def run(self, job_id: str, req: TTSRequest) -> TTSResult:
        job_dir, output_wav_path, meta_path = self._prepare_job_dir(job_id)

        # 2. Xử lý file giọng mẫu (Ref Audio)
        user_audio_path = getattr(req, "ref_audio_path", None) or req.params.get("sample_audio_path")
        current_ref_audio = user_audio_path or self.default_ref_audio
        if not user_audio_path:
            print(f"ℹ️ [Job {job_id}] Dùng giọng mẫu mặc định.")

        # 3. Tạo câu lệnh
        req.params["ref_audio_path"] = current_ref_audio
        cmd = build_xtts_command(
            python_path=self.venv_python,
            script_path=self.script_path,
            input_text=req.text,
            output_path=str(output_wav_path),
            params=req.params
        )

        import time
        start_t = time.time()
        self._run_subprocess(cmd)
        runtime = time.time() - start_t

        # 4. Ghi Meta Data
        self._save_metadata(meta_path, {
            "job_id": job_id,
            "model": "XTTSv2",
            "text": req.text,
            "ref_audio": str(current_ref_audio),
            "runtime": runtime,
            **req.params
        })

        return TTSResult(
            audio_path=str(output_wav_path),
            meta_path=str(meta_path)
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
                "sample_audio_path": {
                    "type": "file", 
                    "optional": True
                },
                "sample_text": {
                    "type": "string", 
                    "default": None,
                    "optional": True
                },
                "use_vinorm": {
                    "type": "bool", 
                    "default": False
                }
            }
        }
