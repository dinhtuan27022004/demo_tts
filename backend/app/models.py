from dataclasses import dataclass, field
from enum import Enum
from typing import Optional, Any
import time

class JobStatus(str, Enum):
    QUEUED = "queued"
    RUNNING = "running"
    DONE = "done"
    FAILED = "failed"

@dataclass
class TTSRequest:
    model: str
    text: str
    language: str = "vi"
    params: dict[str, Any] = field(default_factory=dict)

@dataclass
class TTSResult:
    audio_path: str
    meta_path: str

@dataclass
class Job:
    job_id: str
    request: TTSRequest
    status: JobStatus = JobStatus.QUEUED
    progress: float = 0.0
    result: Optional[TTSResult] = None
    error: Optional[str] = None
    created_at: float = field(default_factory=time.time)
    start_time: Optional[float] = None
    runtime: Optional[float] = None
