import subprocess, json
from pathlib import Path
from app.runners.base import Runner
from app.models import TTSRequest, TTSResult

ARTIFACT_DIR = Path("artifacts")

class SubprocessRunner(Runner):
    def __init__(self, cmd: list[str]):
        self.cmd = cmd  # ['/path/to/venv/bin/python', 'runner.py']

    def run(self, job_id: str, req: TTSRequest) -> TTSResult:
        job_dir = ARTIFACT_DIR / job_id
        job_dir.mkdir(parents=True, exist_ok=True)

        req_path = job_dir / "request.json"
        with req_path.open("w") as f:
            json.dump(req.__dict__, f)

        subprocess.run(
            self.cmd + ["--job_id", job_id, "--request", str(req_path)],
            check=True
        )

        return TTSResult(
            audio_path=str(job_dir / "output.wav"),
            meta_path=str(job_dir / "meta.json"),
        )
