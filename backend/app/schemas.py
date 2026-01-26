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
    result: Optional[dict] = None
    error: Optional[str] = None
    runtime: Optional[float] = None

class ParameterConfig(BaseModel):
    type: str
    default: Optional[Any] = None
    min: Optional[float] = None
    max: Optional[float] = None
    options: Optional[list[str]] = None
    optional: bool = False
    label: Optional[str] = None

class ModelConfigResponse(BaseModel):
    model: str
    parameters: dict[str, ParameterConfig]
