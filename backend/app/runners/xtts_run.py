import subprocess
import json
import os
from pathlib import Path
from app.runners.base import Runner
from app.models import TTSRequest, TTSResult

# =========================================================================
# 1. CẤU HÌNH MÔI TRƯỜNG (Lấy từ MODEL_CONFIG của bạn)
# =========================================================================
MODEL_CONFIG = {
    "XTTSv2": {
        "python_path": "/home/lamquy/miniconda3/envs/xtts-finetune/bin/python",
        "script_path": "/home/lamquy/Project/TTS/XTTSv2-Finetuning-for-New-Languages/run_xttsv2.py"
    }
}

# Định nghĩa thư mục lưu kết quả
ARTIFACT_DIR = Path("artifacts")

class XTTSRunner(Runner):
    def __init__(self):
        # Lấy cấu hình cho XTTSv2
        config = MODEL_CONFIG.get("XTTSv2")
        
        # Gán đường dẫn từ Config
        self.venv_python = config["python_path"]
        self.script_path = config["script_path"]
        
        # File giọng mẫu mặc định (Dùng khi user không upload)
        self.default_ref_audio = "/home/lamquy/Project/TTS/F5-TTS-Vietnamese/samples/ref/ref.wav"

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
        # 1. Tạo thư mục output cho Job này
        job_dir = ARTIFACT_DIR / job_id
        job_dir.mkdir(parents=True, exist_ok=True)
        
        output_wav_path = job_dir / "output.wav"
        meta_path = job_dir / "meta.json"

        # 2. Xử lý file giọng mẫu (Ref Audio)
        # Ưu tiên: File upload (ref_audio_path) -> File params -> File mặc định
        user_audio_path = getattr(req, "ref_audio_path", None)
        if not user_audio_path: 
            user_audio_path = req.params.get("sample_audio_path")
            
        current_ref_audio = user_audio_path
        # Nếu vẫn None hoặc chuỗi "None" -> Dùng mặc định
        if not current_ref_audio or str(current_ref_audio) == "None":
            current_ref_audio = self.default_ref_audio
            print(f"ℹ️ [Job {job_id}] Dùng giọng mẫu mặc định.")

        # 3. Tạo câu lệnh để gọi sang môi trường cũ
        cmd = [
            self.venv_python,  # <-- Dùng python của env xtts-finetune
            self.script_path,  # <-- Chạy file run_xttsv2.py
            "--text", req.text,
            "--ref_audio", str(current_ref_audio),
            "--output_file", str(output_wav_path)
        ]

        print(f"🚀 [Job {job_id}] Bắt đầu chạy XTTSv2...")
        
        try:
            # Gọi Subprocess
            result = subprocess.run(
                cmd,
                capture_output=True,
                text=True,
                check=True,       # Nếu script lỗi, nó sẽ nhảy xuống except ngay
                encoding="utf-8"  # Để đọc được tiếng Việt trong log
            )
            # Nếu cần debug kỹ thì bỏ comment dòng dưới để xem log script
            # print(result.stdout)
            
        except subprocess.CalledProcessError as e:
            # Bắt lỗi từ script run_xttsv2.py
            print(f"❌ [XTTS Error] Script failed with code {e.returncode}")
            print(f"Stderr: {e.stderr}")
            raise RuntimeError(f"XTTS Inference Failed: {e.stderr}")
        except FileNotFoundError:
            # Bắt lỗi nếu đường dẫn python sai
            raise RuntimeError(f"Không tìm thấy môi trường Python tại: {self.venv_python}")

        # 4. Ghi Meta Data để lưu lại thông tin
        with meta_path.open("w", encoding="utf-8") as f:
            json.dump({
                "job_id": job_id,
                "model": "XTTSv2",
                "text": req.text,
                "ref_audio": str(current_ref_audio),
                "script_used": self.script_path
            }, f, ensure_ascii=False)

        # 5. Trả kết quả về cho Worker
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
                }
            }
        }
