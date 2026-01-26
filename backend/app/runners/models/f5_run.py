import os
import os.path
from app.runners.base import Runner
from app.models import TTSRequest, TTSResult
from app.runners.build_cmd import build_f5_command

class F5Runner(Runner):
    def __init__(self):
        # 1. CẤU HÌNH ĐƯỜNG DẪN (Lấy từ môi trường)
        self.project_root = os.getenv("F5_PROJECT_ROOT", "/home/lamquy/Project/TTS/F5-TTS-Vietnamese")
        self.cli_path = os.getenv("F5_CLI_PATH", "/home/lamquy/miniconda3/envs/f5-tts/bin/f5-tts_infer-cli")
        
        self.vocab_file = os.path.join(self.project_root, "ckpts/vocab.txt")
        self.ckpt_file = os.path.join(self.project_root, "ckpts/model_500000.pt")
        
        # File giọng mẫu dự phòng (Khi user không upload)
        self.default_ref_audio = os.getenv("F5_DEFAULT_REF_AUDIO", os.path.join(self.project_root, "samples/ref/ref.wav"))

    def run(self, job_id: str, req: TTSRequest) -> TTSResult:
        job_dir, output_wav_path, meta_path = self._prepare_job_dir(job_id)
        output_wav_name = output_wav_path.name

        # 1. Lấy thông tin audio từ request
        user_audio_path = getattr(req, "ref_audio_path", None) or req.params.get("sample_audio_path")
        user_ref_text = req.params.get("sample_text", "").strip()

        # 2. Quyết định dùng Voice nào và Text nào
        if not user_audio_path or str(user_audio_path) == "None":
            # TRƯỜNG HỢP: KHÔNG CÓ AUDIO -> Dùng mặc định cả đôi
            current_ref_audio = self.default_ref_audio
            ref_text = "Cả hai bên hãy cố gắng hiểu cho nhau"
            print(f"ℹ️ [Job {job_id}] No audio provided. Using default voice & text.")
        else:
            # TRƯỜNG HỢP: CÓ AUDIO -> Phải dùng đúng text của audio đó
            current_ref_audio = user_audio_path
            # Nếu user gửi kèm text thì dùng, nếu không thì để trống (hoặc bạn tự điền text của file đó vào đây)
            ref_text = user_ref_text 
            print(f"ℹ️ [Job {job_id}] User audio detected. Ref text: '{ref_text}'")

        # 3. Các tham số khác
        speed = req.params.get("speed", 1.0)
        temperature = req.params.get("temperature", 1.0)
        top_k = req.params.get("top_k", 50)

        # 4. CẬP NHẬT PARAMS ĐỂ BUILD COMMAND
        req.params.update({
            "ref_audio_path": current_ref_audio,
            "ref_text": ref_text,
            "speed": speed,
            "temperature": temperature,
            "top_k": top_k,
            "vocab_file": self.vocab_file if os.path.exists(self.vocab_file) else None,
            "ckpt_file": self.ckpt_file if os.path.exists(self.ckpt_file) else None
        })

        # 5. XÂY DỰNG CÂU LỆNH & THỰC THI
        cmd = build_f5_command(
            cli_path=self.cli_path,
            input_text=req.text,
            output_dir=str(job_dir),
            output_file=output_wav_name,
            params=req.params
        )

        # 5. THỰC THI
        print(f"🎤 [Job {job_id}] Đang chạy F5-TTS...")
        import time
        start_t = time.time()
        self._run_subprocess(cmd)
        runtime = time.time() - start_t

        # 6. LƯU METADATA
        self._save_metadata(meta_path, {
            "job_id": job_id,
            "model": "F5-TTS",
            "ref_audio_used": str(current_ref_audio),
            "ref_text_used": ref_text,
            "runtime": runtime,
            **req.params
        })

        return TTSResult(audio_path=str(output_wav_path), meta_path=str(meta_path))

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
                },
                "use_vinorm": {
                    "type": "bool", 
                    "default": False
                }
            }
        }