from fastapi import APIRouter, HTTPException
from app.schemas import JobCreate, JobCreateResponse, JobStatusResponse
from app.models import TTSRequest
from app.utils.file_util import save_sample_audio_file
from fastapi import Form, File, UploadFile, BackgroundTasks
from fastapi.responses import FileResponse

router = APIRouter()

def setup_routes(service):
    @router.post("/jobs", response_model=JobCreateResponse)
    async def create_job(
        model: str = Form(...),
        text: str = Form(...),
        language: str = Form("vi"),
        preset_voice: str | None = Form(None),

        audio: UploadFile | None = File(None),
    ):  
        if audio != None:
            sample_audio_path = save_sample_audio_file(audio.file)
        else:
            sample_audio_path = None
        print(model)
        print(text)
        print(language)
        print(sample_audio_path)
        print(preset_voice)

        req = TTSRequest(
            model=model,
            text=text,
            language=language,
            params={
                "sample_audio_path" : sample_audio_path,
                "preset_voice" : preset_voice,
            }
        )
        job = await service.create_job(req)
        return {
            "job_id": job.job_id, 
            "status": job.status
        }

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

    @router.get("/jobs/{job_id}/download")
    def download_job(job_id: str):
        job = service.get_job(job_id)
        if not job:
            raise HTTPException(404)
        if job.status != "done":
            raise HTTPException(status_code=400, detail="Audio is not ready yet")
        
        return FileResponse(
            path=job.result.audio_path, 
            media_type="audio/wav", 
            filename=f"tts_{job_id}.wav" # Tên file khi user tải về
        )
    return router
