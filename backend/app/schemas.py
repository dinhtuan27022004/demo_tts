from pydantic import BaseModel
from typing import Optional, Any

class JobCreate(BaseModel):
    model: str
    text: str
    language: str = "vi"
    params: dict[str, Any] = {}

class JobCreateResponse(BaseModel):
    job_id: str
    status: str

class JobStatusResponse(BaseModel):
    job_id: str
    status: str
    progress: float
    result: Optional[dict] = None
    error: Optional[str] = None
