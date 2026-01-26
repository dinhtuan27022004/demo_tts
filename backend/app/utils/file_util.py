import shutil
from app.utils.path_util import UPLOAD_DIR

def save_sample_audio_file(audio_file):
    audio_path = None
    if audio_file is not None:
        UPLOAD_DIR.mkdir(parents=True, exist_ok=True)
        audio_path = UPLOAD_DIR / audio_file.filename
        with audio_path.open("wb") as f:
            shutil.copyfileobj(audio_file.file, f)
    return audio_path
