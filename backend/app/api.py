from fastapi import APIRouter, HTTPException
from app.schemas import JobCreate, JobCreateResponse, JobStatusResponse, ModelConfigResponse
from app.models import TTSRequest
from app.utils.file_util import save_sample_audio_file
from fastapi import Form, File, UploadFile, BackgroundTasks, Request
from fastapi.responses import FileResponse

router = APIRouter()

def setup_routes(service):
    @router.post("/jobs", response_model=JobCreateResponse)
    async def create_job(
        model: str = Form(...),
        text: str = Form(...),
        language: str = Form("vi"),
        audio: UploadFile | None = File(None),
        temperature: float = Form(1.0),
        top_k: int = Form(50),
        speed: float = Form(1.0),
        preset_voice: str = Form(None),
        sample_text: str = Form(""),
        backbone_repo: str = Form(None),
        codec_repo: str = Form(None),
        speaker: str = Form(None),
        noise_scale: float = Form(None),
        noise_w: float = Form(None),
        sentence_silence: float = Form(None),
    ):  
        
        params = {}
        # Các trường mặc định
        params.update({
            "temperature": temperature,
            "top_k": top_k,
            "speed": speed,
            "preset_voice": preset_voice,
            "sample_text": sample_text,
            "backbone_repo": backbone_repo,
            "codec_repo": codec_repo,

        })
        
        # Xử lý file audio nếu có
        sample_audio_path = None
        if audio is not None:
            path = save_sample_audio_file(audio)
            sample_audio_path = str(path) if path else None
            params["sample_audio_path"] = sample_audio_path

        print(f"Model: {model} | Text: {text} | Params: {params}")

        req = TTSRequest(
            model=model,
            text=text,
            language=language,
            params=params
        )
        job = await service.create_job(req)
        return {
            "job_id": job.job_id, 
            "status": job.status
        }

    @router.get("/jobs/{job_id}", response_model=JobStatusResponse)
    async def get_job(job_id: str):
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
        
        if not job.result:
             # Job done but no result -> Likely error in runner or data corruption
             raise HTTPException(status_code=404, detail="Audio file not found (No result)")

        import os
        if not os.path.exists(job.result.audio_path):
            raise HTTPException(status_code=404, detail="Audio file missing on server")
        
        return FileResponse(
            path=job.result.audio_path, 
            media_type="audio/wav", 
            filename=f"tts_{job_id}.wav" # Tên file khi user tải về
        )
    @router.get("/models/config/{model_name}", response_model=ModelConfigResponse)
    async def get_model_config(model_name: str):
        config = service.get_model_config(model_name)
        if not config:
            raise HTTPException(404, detail=f"Model '{model_name}' not found")
        return {"model": model_name, "parameters": config}

    return router
