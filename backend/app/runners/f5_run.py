import subprocess
import json
import os
from pathlib import Path
from app.runners.base import Runner
from app.models import TTSRequest, TTSResult

# Định nghĩa thư mục lưu kết quả
ARTIFACT_DIR = Path("artifacts")

class F5Runner(Runner):
    def __init__(self):
        # 1. CẤU HÌNH ĐƯỜNG DẪN (Hardcode theo máy của bạn)
        self.project_root = "/home/lamquy/Project/TTS/F5-TTS-Vietnamese"
        self.cli_path = "/home/lamquy/miniconda3/envs/f5-tts/bin/f5-tts_infer-cli"
        
        self.vocab_file = os.path.join(self.project_root, "ckpts/vocab.txt")
        self.ckpt_file = os.path.join(self.project_root, "ckpts/model_500000.pt")
        
        # File giọng mẫu dự phòng (Khi user không upload)
        self.default_ref_audio = "/home/lamquy/Project/TTS/F5-TTS-Vietnamese/samples/ref/ref.wav"

    def run(self, job_id: str, req: TTSRequest) -> TTSResult:
        # 2. CHUẨN BỊ THƯ MỤC OUTPUT
        job_dir = ARTIFACT_DIR / job_id
        job_dir.mkdir(parents=True, exist_ok=True)

        output_wav_name = "output.wav"
        output_wav_path = job_dir / output_wav_name
        meta_path = job_dir / "meta.json"

        # ========================================================================
        # 3. XỬ LÝ REF AUDIO (AN TOÀN TUYỆT ĐỐI)
        # ========================================================================
        
        # Dùng getattr để không bị lỗi AttributeError nếu model thiếu trường
        user_audio_path = getattr(req, "ref_audio_path", None)
        
        # Nếu không tìm thấy, thử tìm trong params (để tương thích ngược)
        if not user_audio_path:
            user_audio_path = req.params.get("sample_audio_path")

        # Logic chọn file cuối cùng:
        current_ref_audio = user_audio_path
        
        # Nếu vẫn là None hoặc chuỗi "None" -> Dùng file mặc định server
        if not current_ref_audio or str(current_ref_audio) == "None":
            print(f"⚠️ [Job {job_id}] Không tìm thấy giọng mẫu upload, dùng mặc định.")
            if os.path.exists(self.default_ref_audio):
                current_ref_audio = self.default_ref_audio
            else:
                # Nếu file mặc định cũng không có thì mới báo lỗi
                raise FileNotFoundError(f"Không tìm thấy file giọng mặc định tại: {self.default_ref_audio}")
        
        # ========================================================================
        # 4. XỬ LÝ REF TEXT & SPEED (FIX LỖI CỦA BẠN Ở ĐÂY)
        # ========================================================================
        
        # Thay vì gọi req.ref_text (gây lỗi), ta dùng getattr
        user_ref_text = getattr(req, "ref_text", None)
        
        # Nếu không có text mẫu, dùng câu mặc định này
        ref_text = user_ref_text if user_ref_text else "cả hai bên hãy cố gắng hiểu cho nhau"
        
        # Lấy speed an toàn
        user_speed = getattr(req, "speed", None)
        if not user_speed:
            user_speed = req.params.get("speed", 1.0)
        speed = user_speed

        # ========================================================================
        # 5. XÂY DỰNG CÂU LỆNH (COMMAND)
        # ========================================================================
        cmd = [
            self.cli_path,
            "--model", "F5TTS_Base",
            "--ref_audio", str(current_ref_audio),
            "--ref_text", ref_text,
            "--gen_text", req.text,
            "--speed", str(speed),
            "--vocoder_name", "vocos",
            "--output_dir", str(job_dir),
            "--output_file", output_wav_name
        ]

        if os.path.exists(self.vocab_file):
            cmd.extend(["--vocab_file", self.vocab_file])
        if os.path.exists(self.ckpt_file):
            cmd.extend(["--ckpt_file", self.ckpt_file])

        # 6. THỰC THI SUBPROCESS
        env = os.environ.copy()
        env["PYTHONUTF8"] = "1"
        
        print(f"🎤 [Job {job_id}] Đang chạy F5-TTS...")
        print(f"   - Ref Audio: {current_ref_audio}")
        print(f"   - Ref Text: {ref_text}")

        try:
            subprocess.run(
                cmd,
                capture_output=True,
                text=True,
                check=True,
                env=env,
                encoding='utf-8'
            )
        except subprocess.CalledProcessError as e:
            print(f"❌ F5 Error STDERR: {e.stderr}")
            raise RuntimeError(f"F5 Inference Failed: {e.stderr}")

        # 7. TẠO METADATA
        meta_data = {
            "job_id": job_id,
            "model": "F5-TTS",
            "text_input": req.text,
            "ref_audio_used": str(current_ref_audio),
            "ref_text_used": ref_text,
            "speed": speed
        }
        
        with meta_path.open("w", encoding="utf-8") as f:
            json.dump(meta_data, f, ensure_ascii=False)

        # 8. TRẢ KẾT QUẢ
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
                "sample_text": {
                    "type": "string", 
                    "default": None, 
                    "optional": True
                },
                "sample_audio_path": {
                    "type": "file", 
                    "optional": True
                }
            }
        }