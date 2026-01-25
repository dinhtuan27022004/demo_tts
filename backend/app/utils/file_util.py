import os
from pathlib import Path
import shutil

UPLOAD_DIR = Path(os.getenv("UPLOAD_DIR"))

UPLOAD_DIR.mkdir(exist_ok=True)

def save_sample_audio_file(audio_file):
    audio_path = None
    if audio_file is not None:
        audio_path = UPLOAD_DIR / audio_file.filename
        with audio_path.open("wb") as f:
            shutil.copyfileobj(audio_file.file, f)
    return audio_path
