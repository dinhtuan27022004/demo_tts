import shutil, uuid, os
from pathlib import Path
from app.utils.path_util import UPLOAD_DIR

def save_sample_audio_file(audio_file):
    audio_path = None
    if audio_file is not None and audio_file.filename:
        UPLOAD_DIR.mkdir(parents=True, exist_ok=True)
        
        # 1. Sanitize filename (basic)
        orig_name = Path(audio_file.filename).name
        # 2. Add unique prefix to avoid collisions
        unique_name = f"{uuid.uuid4().hex}_{orig_name}"
        
        audio_path = (UPLOAD_DIR / unique_name).absolute()
        with audio_path.open("wb") as f:
            shutil.copyfileobj(audio_file.file, f)
            
    return audio_path
