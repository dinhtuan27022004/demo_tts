OK 👍 mình giảm tối đa độ phức tạp, giữ lại những thứ CỐT LÕI cho yêu cầu của bạn:

FastAPI + Uvicorn

Job queue (để không block request)

Nhiều model (runner registry)

Có thể chạy model cùng env hoặc khác venv (subprocess)

❌ chưa cần log, ❌ chưa cần metrics

1️⃣ Cấu trúc thư mục tối giản – chuẩn – dễ hiểu
backend/
  app/
    main.py              # FastAPI app + startup worker
    api.py               # HTTP endpoints
    schemas.py           # Request / Response schema
    models.py            # Domain: Job, TTSRequest, TTSResult
    service.py           # JobService (use-case)
    worker.py            # Worker loop + queue
    runners/
      base.py            # Runner interface
      registry.py        # Đăng ký runner theo model name
      dummy.py           # Ví dụ runner chạy trong cùng env
      subprocess.py      # Runner gọi sang venv khác
  artifacts/             # output/{job_id}/output.wav, meta.json


👉 Chỉ 1 cấp thư mục, không chia domain/infra/orchestration nữa để bạn dễ debug.

2️⃣ Code ví dụ (chạy được)
app/models.py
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

app/schemas.py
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

app/runners/base.py
from abc import ABC, abstractmethod
from app.models import TTSRequest, TTSResult

class Runner(ABC):
    @abstractmethod
    def run(self, job_id: str, req: TTSRequest) -> TTSResult:
        ...

app/runners/dummy.py (chạy trong cùng env)
import wave, math, json
from pathlib import Path
from app.runners.base import Runner
from app.models import TTSRequest, TTSResult

ARTIFACT_DIR = Path("artifacts")

class DummyRunner(Runner):
    def run(self, job_id: str, req: TTSRequest) -> TTSResult:
        job_dir = ARTIFACT_DIR / job_id
        job_dir.mkdir(parents=True, exist_ok=True)

        wav_path = job_dir / "output.wav"
        meta_path = job_dir / "meta.json"

        sr = 22050
        with wave.open(str(wav_path), "wb") as wf:
            wf.setnchannels(1)
            wf.setsampwidth(2)
            wf.setframerate(sr)
            for i in range(sr // 2):
                s = int(12000 * math.sin(2 * math.pi * 440 * i / sr))
                wf.writeframesraw(s.to_bytes(2, "little", signed=True))

        with meta_path.open("w") as f:
            json.dump({"model": req.model, "sr": sr}, f)

        return TTSResult(
            audio_path=str(wav_path),
            meta_path=str(meta_path),
        )

app/runners/subprocess.py (khác venv)
import subprocess, json
from pathlib import Path
from app.runners.base import Runner
from app.models import TTSRequest, TTSResult

ARTIFACT_DIR = Path("artifacts")

class SubprocessRunner(Runner):
    def __init__(self, cmd: list[str]):
        self.cmd = cmd  # ['/path/to/venv/bin/python', 'runner.py']

    def run(self, job_id: str, req: TTSRequest) -> TTSResult:
        job_dir = ARTIFACT_DIR / job_id
        job_dir.mkdir(parents=True, exist_ok=True)

        req_path = job_dir / "request.json"
        with req_path.open("w") as f:
            json.dump(req.__dict__, f)

        subprocess.run(
            self.cmd + ["--job_id", job_id, "--request", str(req_path)],
            check=True
        )

        return TTSResult(
            audio_path=str(job_dir / "output.wav"),
            meta_path=str(job_dir / "meta.json"),
        )

app/runners/registry.py
from app.runners.dummy import DummyRunner
from app.runners.subprocess import SubprocessRunner

def build_registry():
    return {
        "dummy": DummyRunner(),
        # "xttsv2": SubprocessRunner([...])
    }

app/worker.py
import asyncio
from app.runners.registry import build_registry
from app.models import JobStatus

class Worker:
    def __init__(self, jobs: dict, queue: asyncio.Queue):
        self.jobs = jobs
        self.queue = queue
        self.runners = build_registry()

    async def run(self):
        while True:
            job_id = await self.queue.get()
            job = self.jobs[job_id]

            try:
                job.status = JobStatus.RUNNING
                job.progress = 0.2

                runner = self.runners[job.request.model]
                result = runner.run(job_id, job.request)

                job.result = result
                job.status = JobStatus.DONE
                job.progress = 1.0
            except Exception as e:
                job.status = JobStatus.FAILED
                job.error = str(e)
            finally:
                self.queue.task_done()

app/service.py
import asyncio, secrets, time
from app.models import Job, TTSRequest
from app.worker import Worker

class JobService:
    def __init__(self):
        self.jobs: dict[str, Job] = {}
        self.queue: asyncio.Queue[str] = asyncio.Queue()
        self.worker = Worker(self.jobs, self.queue)

    async def start(self):
        asyncio.create_task(self.worker.run())

    async def create_job(self, req: TTSRequest) -> Job:
        job_id = f"{int(time.time())}_{secrets.token_hex(4)}"
        job = Job(job_id=job_id, request=req)
        self.jobs[job_id] = job
        await self.queue.put(job_id)
        return job

    def get_job(self, job_id: str) -> Job | None:
        return self.jobs.get(job_id)

app/api.py
from fastapi import APIRouter, HTTPException
from app.schemas import JobCreate, JobCreateResponse, JobStatusResponse
from app.models import TTSRequest

router = APIRouter()

def setup_routes(service):
    @router.post("/jobs", response_model=JobCreateResponse)
    async def create_job(payload: JobCreate):
        job = await service.create_job(TTSRequest(**payload.model_dump()))
        return {"job_id": job.job_id, "status": job.status}

    @router.get("/jobs/{job_id}", response_model=JobStatusResponse)
    def get_job(job_id: str):
        job = service.get_job(job_id)
        if not job:
            raise HTTPException(404)
        return {
            "job_id": job.job_id,
            "status": job.status,
            "progress": job.progress,
            "result": job.result.__dict__ if job.result else None,
            "error": job.error,
        }

    return router

app/main.py
from fastapi import FastAPI
from app.api import setup_routes
from app.service import JobService

service = JobService()

app = FastAPI(title="TTS Backend (Simple)")

app.include_router(setup_routes(service))

@app.on_event("startup")
async def startup():
    await service.start()

3️⃣ Luồng chạy (cực ngắn – dễ nhớ)
POST /jobs

main.py

tạo JobService

start worker

api.py:create_job

parse request

gọi JobService.create_job

service.py:create_job

tạo Job

push job_id vào queue

Worker xử lý

worker.py:run

lấy job_id từ queue

chọn runner trong runners/registry.py

gọi runner.run()

Runner

dummy.py hoặc subprocess.py

sinh output.wav, meta.json

trả TTSResult

Poll

GET /jobs/{id}

trả status / progress / artifact path