from fastapi import APIRouter, HTTPException
from app.schemas import JobCreate, JobCreateResponse, JobStatusResponse, ModelConfigResponse
from app.models import TTSRequest
from app.utils.file_util import save_sample_audio_file
from fastapi import Form, File, UploadFile, BackgroundTasks, Request
from fastapi.responses import FileResponse
from vinorm import TTSnorm 
def setup_routes(service):
    router = APIRouter()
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
        noise_scale: float = Form(None),
        noise_w: float = Form(None),
        sentence_silence: float = Form(None),
        volume: float = Form(None),
        use_vinorm: bool = Form(False)
    ):  
        
        if use_vinorm:
            text = TTSnorm(text)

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
            "noise_scale": noise_scale,
            "noise_w": noise_w,
            "sentence_silence": sentence_silence,
            "volume": volume,
            "use_vinorm": use_vinorm,
        })
        
        # Xử lý file audio nếu có
        sample_audio_path = None
        if audio and audio.filename:
            try:
                path = save_sample_audio_file(audio)
                if path:
                    print(f"Saved sample audio to: {path}")
                    sample_audio_path = str(path)
                    params["sample_audio_path"] = sample_audio_path
                else:
                    print("Warning: save_sample_audio_file returned None")
            except Exception as e:
                print(f"Error saving audio file: {e}")
                raise HTTPException(status_code=500, detail=f"Could not save uploaded audio: {str(e)}")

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
            "runtime": job.runtime,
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
