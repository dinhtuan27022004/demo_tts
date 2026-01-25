import os
from pathlib import Path

# Centralized environment variable management for paths
ARTIFACT_DIR = Path(os.getenv("ARTIFACT_DIR", "artifacts"))
UPLOAD_DIR = Path(os.getenv("UPLOAD_DIR", "uploads"))

def get_artifact_dir() -> Path:
    ARTIFACT_DIR.mkdir(exist_ok=True)
    return ARTIFACT_DIR

def get_upload_dir() -> Path:
    UPLOAD_DIR.mkdir(exist_ok=True)
    return UPLOAD_DIR
