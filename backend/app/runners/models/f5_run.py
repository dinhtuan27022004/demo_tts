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

        # 3. XỬ LÝ REF AUDIO & PARAMS
        user_audio_path = getattr(req, "ref_audio_path", None) or req.params.get("sample_audio_path")
        current_ref_audio = user_audio_path
        
        if not current_ref_audio or str(current_ref_audio) == "None":
            if os.path.exists(self.default_ref_audio):
                current_ref_audio = self.default_ref_audio
            else:
                raise FileNotFoundError(f"Không tìm thấy file giọng mặc định tại: {self.default_ref_audio}")
        
        ref_text = getattr(req, "ref_text", None) or "cả hai bên hãy cố gắng hiểu cho nhau"
        speed = getattr(req, "speed", None) or req.params.get("speed", 1.0)

        # 4. XÂY DỰNG CÂU LỆNH
        req.params.update({
            "ref_audio_path": current_ref_audio,
            "ref_text": ref_text,
            "speed": speed,
            "vocab_file": self.vocab_file if os.path.exists(self.vocab_file) else None,
            "ckpt_file": self.ckpt_file if os.path.exists(self.ckpt_file) else None
        })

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
            "text_input": req.text,
            "ref_audio_used": str(current_ref_audio),
            "ref_text_used": ref_text,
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