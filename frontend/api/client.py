import requests
import os

BASE_URL = os.getenv("BACKEND_URL", "http://localhost:8200")

def get_model_config(model_name: str):
    """Fetch model parameters and configurations."""
    try:
        response = requests.get(f"{BASE_URL}/models/config/{model_name}")
        response.raise_for_status()
        return response.json()
    except Exception as e:
        print(f"Error fetching config for {model_name}: {e}")
        return None

def create_job(payload: dict, audio_file=None):
    """
    Create a new TTS job.
    Payload should contain keys that match Form fields in backend api.py.
    """
    try:
        files = {}
        if audio_file:
            files["audio"] = (audio_file.name, audio_file, audio_file.type)
        
        # Prepare data for Form fields
        data = {k: v for k, v in payload.items() if v is not None}
        
        response = requests.post(f"{BASE_URL}/jobs", data=data, files=files if files else None)
        response.raise_for_status()
        return response.json()
    except Exception as e:
        print(f"Error creating job: {e}")
        return None

def get_job_status(job_id: str):
    """Get status and result of a job."""
    try:
        response = requests.get(f"{BASE_URL}/jobs/{job_id}")
        response.raise_for_status()
        return response.json()
    except Exception as e:
        print(f"Error fetching job status for {job_id}: {e}")
        return None

def get_audio_url(file_path: str):
    """Generate URL to access result audio file if served statically, or proxy it."""
    # If the backend serves artifacts statically:
    if file_path.startswith("artifacts/"):
        return f"{BASE_URL}/{file_path}"
    return None
