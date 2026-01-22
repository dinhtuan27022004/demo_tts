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
