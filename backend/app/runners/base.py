import os
import json
import subprocess
from abc import ABC, abstractmethod
from pathlib import Path
from app.models import TTSRequest, TTSResult
from app.utils.path_util import get_artifact_dir

class Runner(ABC):
    """
    Abstract Base Class for all TTS Runners.
    """

    @abstractmethod
    def run(self, job_id: str, req: TTSRequest) -> TTSResult:
        """Execute the TTS generation."""
        pass

    @abstractmethod
    def get_config(self) -> dict:
        """Return the configuration parameters for the runner."""
        pass

    def _prepare_job_dir(self, job_id: str) -> tuple[Path, Path, Path]:
        """Setup job directory and return (job_dir, wav_path, meta_path)."""
        job_dir = get_artifact_dir() / job_id
        job_dir.mkdir(parents=True, exist_ok=True)
        return job_dir, job_dir / "output.wav", job_dir / "meta.json"

    def _run_subprocess(self, cmd: list[str], cwd: str = None, env: dict = None) -> int:
        """Helper to run a subprocess and stream output."""
        print(f"Executing command: {' '.join(cmd)}")
        process = subprocess.Popen(
            cmd,
            stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT,
            text=True,
            cwd=cwd
        )
        for line in process.stdout:
            print(line, end="")
        return process.wait()

    def _save_metadata(self, path: Path, data: dict):
        """Standard helper to save metadata JSON."""
        with path.open("w", encoding="utf-8") as f:
            json.dump(data, f, ensure_ascii=False, indent=2)