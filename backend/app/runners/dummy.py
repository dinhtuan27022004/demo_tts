import wave, math, json
from pathlib import Path
from app.runners.base import Runner
from app.models import TTSRequest, TTSResult

ARTIFACT_DIR = Path("artifacts")

class DummyRunner(Runner):
    def run(self, job_id: str, req: TTSRequest) -> TTSResult:
        job_dir = ARTIFACT_DIR / job_id
        job_dir.mkdir(parents=True, exist_ok=True)

        wav_path = job_dir / "output.wav"
        meta_path = job_dir / "meta.json"

        sr = 22050
        with wave.open(str(wav_path), "wb") as wf:
            wf.setnchannels(1)
            wf.setsampwidth(2)
            wf.setframerate(sr)
            for i in range(sr // 2):
                s = int(12000 * math.sin(2 * math.pi * 440 * i / sr))
                wf.writeframesraw(s.to_bytes(2, "little", signed=True))

        with meta_path.open("w") as f:
            json.dump({"model": req.model, "sr": sr}, f)

        return TTSResult(
            audio_path=str(wav_path),
            meta_path=str(meta_path),
        )
