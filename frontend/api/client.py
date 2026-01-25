import requests
import os
import streamlit as st

BASE_URL = os.getenv("BACKEND_URL", "http://localhost:8000")

def _safe_request(method, endpoint, **kwargs):
    """Helper for standardized API requests."""
    try:
        url = f"{BASE_URL}/{endpoint.lstrip('/')}"
        response = requests.request(method, url, **kwargs)
        response.raise_for_status()
        return response.json()
    except Exception as e:
        st.error(f"API Error ({endpoint}): {str(e)}")
        return None

def get_model_config(model_name: str):
    return _safe_request("GET", f"models/config/{model_name}")

def create_job(payload: dict, audio_file=None):
    files = {"audio": (audio_file.name, audio_file, audio_file.type)} if audio_file else None
    data = {k: v for k, v in payload.items() if v is not None}
    return _safe_request("POST", "jobs", data=data, files=files)

def get_job_status(job_id: str):
    return _safe_request("GET", f"jobs/{job_id}")

def get_audio_url(job_id: str):
    return f"{BASE_URL}/jobs/{job_id}/download" if job_id else None
